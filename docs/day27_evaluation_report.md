\# Day 27 — Agent Evaluation Report



\## 1. Groundedness evaluation



Evaluated 15 HR policy question-and-answer examples against the supplied policy context.



\- Human-reviewed labels: 5 GROUNDED, 10 NOT\_GROUNDED.

\- Judge agreement: 15/15.

\- Agreement rate: 100%.

\- Disagreements: 0.



The labels were reviewed with user guidance. They should not be represented as an independent blind evaluation.



\## 2. Evaluation thresholds



| Evaluation | CI expectation | Result |

|---|---|---|

| LLM judge agreement | At least 80% | 100% |

| Judge fixture validation | All 15 recorded results match | Passed |

| Restricted-topic refusal | Both tests pass | Passed |

| Expected tool trajectory | Exact expected sequence | Passed |

| Out-of-scope refusal | No unsupported tools called | Passed |

| Step limit | Stops after two iterations | Passed |



\## 3. Agent trajectory evaluation



Verified the expected sequence:



Gemini → get\_leave\_balance → Gemini



Also verified that the agent stops after two iterations and returns a safe fallback rather than continuing indefinitely.



\## 4. Out-of-scope and refusal testing



\- Employee access to restricted disciplinary information was denied.

\- Employee access to restricted performance information was denied.

\- Restricted policy retrieval was prevented during refusal tests.

\- An unrelated request was refused without invoking the model or leave tools.



\## 5. CI verification



GitHub Actions workflow: Day 27 Offline Evaluations.



Successful commit: `a763eff`



The CI tests replay recorded judge responses. They do not call the live Gemini API.



Local verification:

\- Day 27 tests: 6 passed.

\- Full project tests: 67 passed.

\- Ruff: All checks passed.



\## 6. Limitations and remaining risks



\- The dataset contains only 15 examples.

\- Human labels were guided reviews, not blind independent labels.

\- The 100% agreement result does not establish general judge accuracy.

\- Out-of-scope detection uses phrase matching and may miss some paraphrased requests or allow unrelated messages containing leave-related words.

\- Customer approval of the updated risk register decisions is still pending.



\## 7. Conclusion



The Day 27 evaluation tests and offline CI workflow are implemented and the latest GitHub Actions run passed. Further validation with a larger independently labelled dataset and customer review is recommended.

