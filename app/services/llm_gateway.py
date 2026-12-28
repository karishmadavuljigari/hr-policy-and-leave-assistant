import logging
import os
from decimal import Decimal

logger = logging.getLogger(__name__)

from google.genai import types

# Paid-equivalent Gemini 3.5 Flash-Lite pricing (USD per million tokens).
INPUT_RATE_PER_MILLION = Decimal("0.30")
OUTPUT_RATE_PER_MILLION = Decimal("2.50")

FALLBACK_INPUT_RATE_PER_MILLION = Decimal("0.25")
FALLBACK_OUTPUT_RATE_PER_MILLION = Decimal("1.50")

CACHED_INPUT_RATE_PER_MILLION = Decimal("0.03")
FALLBACK_CACHED_INPUT_RATE_PER_MILLION = Decimal("0.025")

from app.services.cost_tracker import (
    calculate_token_cost,
    log_llm_usage,
    release_daily_budget,
    reserve_daily_budget,
    settle_daily_budget,
)
from app.services.embedding_service import get_gemini_client


class LLMBudgetExceededError(Exception):
    """Raised when an employee has insufficient daily LLM budget."""

def get_daily_budget() -> Decimal:
    """Read the configured daily budget in USD."""

    value = os.getenv("LLM_DAILY_BUDGET_USD", "1.00")
    budget = Decimal(value)

    if budget <= 0:
        raise ValueError("Daily LLM budget must be positive.")

    return budget


def get_fallback_model() -> str:
    """Return the configured fallback Gemini model."""

    model = os.getenv("GEMINI_FALLBACK_MODEL", "").strip()

    if not model:
        raise RuntimeError("GEMINI_FALLBACK_MODEL is missing.")

    return model

def is_retryable_gemini_error(error: Exception) -> bool:
    """Identify temporary Gemini errors suitable for fallback."""

    status_code = getattr(error, "code", None)

    if status_code is None:
        status_code = getattr(error, "status_code", None)

    return status_code in (429, 500, 502, 503, 504)
def is_cost_control_enabled() -> bool:
    """Check whether LLM cost control is enabled."""

    return os.getenv(
        "LLM_COST_CONTROL_ENABLED",
        "true",
    ).strip().lower() == "true"

def is_llm_kill_switch_enabled() -> bool:
    """Check whether all LLM generation is disabled."""

    return os.getenv(
        "LLM_KILL_SWITCH",
        "false",
    ).strip().lower() == "true"

def reserve_llm_budget(
    employee_id: str,
    estimated_cost_usd: Decimal,
):
    """Reserve budget before sending a request to Gemini."""

    if not is_cost_control_enabled():
        raise RuntimeError("LLM cost control is disabled.")

    return reserve_daily_budget(
        employee_id=employee_id,
        estimated_cost_usd=estimated_cost_usd,
        daily_limit_usd=get_daily_budget(),
    )

def extract_token_usage(response) -> dict:
    """Extract token counts reported by Gemini."""

    usage = response.usage_metadata

    if usage is None:
        raise RuntimeError("Gemini did not return token usage metadata.")

    return {
        "input_tokens": usage.prompt_token_count or 0,
        "output_tokens": usage.candidates_token_count or 0,
        "thinking_tokens": usage.thoughts_token_count or 0,
        "cached_tokens": usage.cached_content_token_count or 0,
        "total_tokens": usage.total_token_count or 0,
    }

def calculate_gemini_cost(
    usage: dict,
    model_name: str,
) -> Decimal:
    """Calculate paid-equivalent Gemini cost, including cache discounts."""

    input_rate, output_rate = get_model_rates(model_name)
    cached_rate = get_cached_input_rate(model_name)

    input_tokens = usage["input_tokens"]
    cached_tokens = usage["cached_tokens"]

    if cached_tokens < 0 or cached_tokens > input_tokens:
        raise ValueError("Cached tokens must be within the input token count.")

    regular_input_tokens = input_tokens - cached_tokens

    regular_input_cost = calculate_token_cost(
        input_tokens=regular_input_tokens,
        output_tokens=0,
        input_rate_per_million=input_rate,
        output_rate_per_million=output_rate,
    )

    cached_input_cost = calculate_token_cost(
        input_tokens=cached_tokens,
        output_tokens=0,
        input_rate_per_million=cached_rate,
        output_rate_per_million=output_rate,
    )

    output_cost = calculate_token_cost(
        input_tokens=0,
        output_tokens=(
            usage["output_tokens"] + usage["thinking_tokens"]
        ),
        input_rate_per_million=input_rate,
        output_rate_per_million=output_rate,
    )

    return regular_input_cost + cached_input_cost + output_cost

def count_prompt_tokens(
    model_name: str,
    prompt,
    config=None,
) -> int:
    """Count request tokens, including system instructions and tools."""

    client = get_gemini_client()

    count_config = None

    if config is not None:
        count_config = types.CountTokensConfig(
            system_instruction=config.system_instruction,
            tools=config.tools,
            generation_config=types.GenerationConfig(
                temperature=config.temperature,
                max_output_tokens=config.max_output_tokens,
            ),
        )

    response = client.models.count_tokens(
        model=model_name,
        contents=prompt,
        config=count_config,
    )

    if response.total_tokens is None:
        raise RuntimeError("Gemini did not return a prompt token count.")

    return response.total_tokens

def estimate_request_cost(
    model_name: str,
    prompt,
    max_output_tokens: int,
    config=None,
) -> Decimal:
    """Estimate maximum request cost before generation."""

    input_tokens = count_prompt_tokens(
        model_name=model_name,
        prompt=prompt,
        config=config,
    )

    input_rate, output_rate = get_model_rates(model_name)

    return calculate_token_cost(
        input_tokens=input_tokens,
        output_tokens=max_output_tokens,
        input_rate_per_million=input_rate,
        output_rate_per_million=output_rate,
    )


def generate_with_budget(
    employee_id: str,
    model_name: str,
    prompt=None,
    config=None,
    contents=None,
):
    """Generate using primary model, with controlled fallback."""

    request_contents = contents if contents is not None else prompt

    if is_llm_kill_switch_enabled():
        raise RuntimeError(
            "LLM generation is currently disabled by the kill switch."
        )

    if request_contents is None:
        raise ValueError("A prompt or contents value is required.")

    max_output_tokens = config.max_output_tokens

    # First, estimate and reserve budget for the primary model.
    estimated_cost = estimate_request_cost(
        model_name=model_name,
        prompt=request_contents,
        max_output_tokens=max_output_tokens,
        config=config,
    )

    reservation_id = reserve_llm_budget(
        employee_id=employee_id,
        estimated_cost_usd=estimated_cost,
    )

    if reservation_id is None:
        logger.warning("Primary LLM request blocked: daily budget exhausted.")
        raise LLMBudgetExceededError(
            "Your daily LLM budget has been exhausted."
        )
    try:
        client = get_gemini_client()

        response = client.models.generate_content(
            model=model_name,
            contents=request_contents,
            config=config,
        )

    except Exception as primary_error:
        release_daily_budget(reservation_id)

        fallback_model = get_fallback_model()

        if (
            not is_retryable_gemini_error(primary_error)
            or fallback_model == model_name
        ):
            raise

        # Reserve budget using the fallback model's pricing.
        model_name = fallback_model

        estimated_cost = estimate_request_cost(
            model_name=model_name,
            prompt=request_contents,
            max_output_tokens=max_output_tokens,
            config=config,
        )

        reservation_id = reserve_llm_budget(
            employee_id=employee_id,
            estimated_cost_usd=estimated_cost,
        )

        if reservation_id is None:
            logger.warning("Fallback LLM request blocked: daily budget exhausted.")
            raise LLMBudgetExceededError(
                "Daily budget exhausted; fallback was not attempted."
            ) from primary_error

        try:
            response = client.models.generate_content(
                model=model_name,
                contents=request_contents,
                config=config,
            )

        except Exception:
            release_daily_budget(reservation_id)
            raise

    # Account for the model that successfully generated the response.
    usage = extract_token_usage(response)

    actual_cost = calculate_gemini_cost(
        usage=usage,
        model_name=model_name,
    )

    settled = settle_daily_budget(
        reservation_id=reservation_id,
        actual_cost_usd=actual_cost,
    )

    if not settled:
        raise RuntimeError("Could not settle the LLM budget.")

    log_llm_usage(
        employee_id=employee_id,
        model_name=model_name,
        input_tokens=usage["input_tokens"],
        output_tokens=usage["output_tokens"],
        thinking_tokens=usage["thinking_tokens"],
        cached_tokens=usage["cached_tokens"],
        estimated_cost_usd=estimated_cost,
        actual_cost_usd=actual_cost,
        request_status="success",
    )

    return response


def get_model_rates(model_name: str) -> tuple[Decimal, Decimal]:
    """Return paid-equivalent input and output rates for a model."""

    if model_name == "gemini-3.5-flash-lite":
        return INPUT_RATE_PER_MILLION, OUTPUT_RATE_PER_MILLION

    if model_name == "gemini-3.1-flash-lite":
        return (
            FALLBACK_INPUT_RATE_PER_MILLION,
            FALLBACK_OUTPUT_RATE_PER_MILLION,
        )

    raise ValueError(f"Pricing is not configured for model: {model_name}")


def get_cached_input_rate(model_name: str) -> Decimal:
    """Return the paid-equivalent cached input rate."""

    if model_name == "gemini-3.5-flash-lite":
        return CACHED_INPUT_RATE_PER_MILLION

    if model_name == "gemini-3.1-flash-lite":
        return FALLBACK_CACHED_INPUT_RATE_PER_MILLION

    raise ValueError(f"Caching pricing is not configured for model: {model_name}")