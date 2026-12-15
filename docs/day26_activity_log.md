\# Day 26 – Activity, Blockers and AI-use Log



\## 1. Work completed



\- Extended the retrieval golden set to 40 questions.

\- Added 20 alternative-phrasing diagnostic questions.

\- Implemented retrieval evaluation for recall@1, recall@3, recall@5, and MRR@5.

\- Preserved baseline evaluation results.

\- Tested hybrid retrieval and compared its results with vector-only retrieval.

\- Restored vector-only retrieval after no measurable improvement.

\- Inspected diagnostic misses, investigated overlapping policy content, and verified document access levels and employee permission filtering.

\- Created a pilot risk register with 12 risks.

\- Created a retrieval improvement plan.

\- Documented lessons learned and remaining questions.



\## 2. Blocked time



\*\*Total blocked minutes:\*\* Not measured.



| Blocker | Impact | Resolution |

|---|---|---|

| Retrieval evaluator initially failed because the retrieval results did not include chunk IDs. | Evaluation could not run. | Added chunk\_id to SQL results and updated the test mock. |

| Hybrid retrieval did not improve evaluation metrics. | Improvement experiment did not meet its objective. | Restored vector-only retrieval and preserved experiment results. |



\## 3. AI-use log



AI assistance was used for:



\- Understanding retrieval evaluation metrics.

\- Reviewing Python retrieval code and debugging the missing chunk ID.

\- Interpreting golden-set and diagnostic evaluation results.

\- Comparing vector-only and hybrid retrieval.

\- Structuring the failure analysis and pilot risk register.

\- Drafting the retrieval improvement plan and lessons learned.



All code changes and commands were reviewed and executed locally. Test results and evaluation metrics were checked against the actual project output.



\## 4. Final status



\- Golden set: 40 questions.

\- Diagnostic set: 20 questions.

\- Automated tests: 61 passed.

\- Golden-set recall@5: 97.5%.

\- Diagnostic recall@5: 90%.

\- Hybrid experiment: No measurable improvement.

\- Stable retrieval implementation: Vector-only.

\- Pilot risk register: 12 risks documented.

