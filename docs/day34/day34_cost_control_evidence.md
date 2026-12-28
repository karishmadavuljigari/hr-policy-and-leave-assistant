\# Day 34 – LLM Cost Control Evidence



\## 1. Objective



Implement centralized LLM cost controls for the HR Policy and Leave Assistant using a controlled gateway, per-user daily budgets, token accounting, fallback routing, and a global kill switch.



\## 2. Implemented controls



\- Centralized Gemini generation through `app/services/llm\_gateway.py`.

\- Primary and fallback model configuration.

\- Per-user daily budget reservation, settlement, and release.

\- Input, output, thinking, and cached-token usage accounting.

\- Per-request cost logging.

\- Global LLM kill switch.

\- Simpler policy questions can use a lower-cost model.

\- Offline batch evaluation support using mocked tests.



\## 3. Model cost estimate



Assumed usage per request: 1,000 input tokens and 200 output tokens.



| Scenario | Estimated cost |

|---|---:|

| Primary model | $0.0008 |

| Simple model | $0.00055 |

| 100 primary calls | $0.0800 |

| Illustrative 60/40 mix | $0.0650 |



These are paid-equivalent estimates, not actual Free Tier charges. The 60/40 routing mix is illustrative and has not been measured.



\## 4. Test evidence



\- Gateway tests: 8 passed.

\- Full test suite: 110 passed.

\- Ruff: all checks passed.

\- Budget exhaustion blocks generation.

\- Fallback budget exhaustion blocks fallback.

\- Retryable errors use the fallback model.

\- Non-retryable errors do not use fallback.

\- Kill switch blocks generation before budget reservation.



One OpenTelemetry deprecation warning remains in a dependency.



\## 5. Safety and limitations



The 100-question dataset and cost report were generated offline. No Gemini API requests were made by the cost estimation script.



Provider-side prompt caching is not active; the project prepares a stable prompt prefix only.



\## 6. Evidence files



\- `evaluation/cost\_100\_questions.json`

\- `evaluation/cost\_100\_report.txt`

\- `tests/test\_llm\_gateway.py`

\- `tests/test\_batch\_evaluation.py`
