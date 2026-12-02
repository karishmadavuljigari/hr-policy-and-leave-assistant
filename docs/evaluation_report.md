\# HR Policy and Leave Assistant — Evaluation Report



\## Evaluation Summary



\- Evaluation date: 2 December 2026

\- Golden-set test cases: 15

\- Passed: 15

\- Failed: 0

\- Pass percentage: 100%



\## Evaluation Coverage



\- Grounded policy answers with citations

\- Employee access restrictions

\- Manager access to restricted policies

\- Unsupported questions returning not found

\- Role-specific policy access

\- Remote work and leave policy questions



\## Result



All 15 golden-set test cases passed.



The evaluation confirms that the assistant provides grounded answers,

enforces role-based restrictions, and avoids inventing answers when

the policy knowledge base does not contain the requested information.



\## Evidence



Detailed machine-readable results:

`evaluation/results/evaluation\_results.json`



Golden test cases:

`evaluation/golden\_set.json`



Evaluation script:

`evaluation/run\_evaluation.py`
