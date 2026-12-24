"""Day 33: send traces to Jaeger (or print them) with OpenTelemetry.

WHAT IS A TRACE?  One request is followed through every step it takes. Each step is a *span*
(it has a name, a start, an end and attributes). Spans nest: the request is the parent, the
retrieval, the model call and the tool call are children. A trace lets you answer "which step
was slow, and which step failed?" (Playbook OBS-01).

WHAT THE DEMO DOES: it pretends to answer one question: retrieval, then a model call, then a
tool call, and records each as a span. It uses the OpenTelemetry names for model calls
(the "GenAI semantic conventions", still in development): see
https://github.com/open-telemetry/semantic-conventions-genai (Playbook OBS-02).

STEPS
  1. Start Jaeger:      docker compose up -d        (see docker-compose.yml in this folder)
  2. Run this file:     python otel_demo.py         (sends traces to http://127.0.0.1:4318)
  3. Open the UI:       http://127.0.0.1:16686  -> choose service "fde-demo" -> Find Traces
  4. Click the trace and read the timeline. Which step took longest?
  Without Jaeger, run:  python otel_demo.py --console    (prints the spans instead)

PRIVACY: never put prompt text or personal data into span attributes (Playbook LOG-02, OBS-13).
Token counts, model names and IDs are fine.
"""

import sys
import time

from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    BatchSpanProcessor,
    ConsoleSpanExporter,
    SimpleSpanProcessor,
)

OTLP_HTTP_ENDPOINT = "http://127.0.0.1:4318/v1/traces"


def make_provider(console: bool, extra_processors=()) -> TracerProvider:
    """Create the tracer provider. The exporter decides where finished spans go."""
    provider = TracerProvider(resource=Resource.create({SERVICE_NAME: "fde-demo"}))
    if console:
        provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
    else:
        # Imported here so the console mode works even without the OTLP package installed.
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import (
            OTLPSpanExporter,
        )

        provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint=OTLP_HTTP_ENDPOINT)))
    for processor in extra_processors:
        provider.add_span_processor(processor)
    return provider


def answer_question(tracer, request_id: str) -> str:
    """The pretend request. Each `with` block is one span."""
    with tracer.start_as_current_span("answer_question") as span:
        span.set_attribute("request.id", request_id)

        with tracer.start_as_current_span("retrieval") as step:
            time.sleep(0.02)
            step.set_attribute("retrieval.chunks", 4)

        # Span name rule from the conventions: "{operation} {model}".
        with tracer.start_as_current_span("chat example-model") as step:
            time.sleep(0.05)
            step.set_attribute("gen_ai.operation.name", "chat")
            step.set_attribute("gen_ai.provider.name", "example-provider")
            step.set_attribute("gen_ai.request.model", "example-model")
            step.set_attribute("gen_ai.usage.input_tokens", 812)
            step.set_attribute("gen_ai.usage.output_tokens", 96)

        with tracer.start_as_current_span("tool ticket_lookup") as step:
            time.sleep(0.01)
            step.set_attribute("tool.name", "ticket_lookup")
        return "done"


def main() -> None:
    provider = make_provider(console="--console" in sys.argv)
    tracer = provider.get_tracer("fde-demo")
    answer_question(tracer, request_id="demo-1")
    provider.shutdown()      # flush: makes sure the last spans are sent before the program ends
    print("Done. Open http://127.0.0.1:16686 if Jaeger is running.")


if __name__ == "__main__":
    main()
