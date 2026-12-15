\# Day 26 – Lessons Learned and Reflection



\## 1. What I learned



1\. A retrieval golden set helps measure whether the expected policy chunk appears in search results.

2\. Recall@1 measures whether the expected chunk is ranked first.

3\. Recall@3 and Recall@5 measure whether the expected chunk appears within the top three or five results.

4\. Mean Reciprocal Rank (MRR) rewards systems that rank the expected result higher.

5\. Alternative question wording can reduce exact-chunk retrieval accuracy even when the required policy information exists.

6\. Hybrid retrieval combines semantic similarity and keyword relevance, but it does not automatically improve results.

7\. Retrieval changes should be measured against a preserved baseline before acceptance.

8\. Role-based permission filtering must remain effective during retrieval improvements.

9\. Exact-chunk retrieval metrics do not always reflect semantic correctness. Another retrieved chunk may contain equivalent policy information.

10\. Similar policy rules across different documents can compete during vector ranking.



\## 2. What I implemented



\- Extended the retrieval golden set to 40 questions, each with an expected policy chunk.

\- Added 20 alternative-phrasing diagnostic questions.

\- Implemented recall@1, recall@3, recall@5, and MRR@5 evaluation.

\- Inspected diagnostic misses and investigated their likely causes.

\- Compared overlapping manager-access chunks 187, 230, and 304 across POL-001, POL-004, and POL-010.

\- Verified that all 12 policy documents were present, active, and effective.

\- Inspected the employee-role SQL permission filter and tested employee retrieval cases.

\- Tested a hybrid retrieval approach.

\- Restored vector-only retrieval after the hybrid experiment failed to improve the results.

\- Updated the failure analysis and retrieval improvement plan.

\- Created a pilot risk register containing 12 risks.



\## 3. Evaluation results



\### Golden set – 40 questions



| Metric | Result |

|---|---:|

| Recall@1 | 82.5% |

| Recall@3 | 97.5% |

| Recall@5 | 100% |

| MRR@5 | 89.25% |



\### Diagnostic set – 20 questions



| Metric | Result |

|---|---:|

| Recall@1 | 65% |

| Recall@3 | 80% |

| Recall@5 | 90% |

| MRR@5 | 74.17% |



The diagnostic set contained 20 investigation cases, not 20 confirmed retrieval failures. Two questions missed their exact expected chunk in the top five, but further inspection found semantically relevant information in other retrieved chunks.



\## 4. What remains unclear



\- Which ranking strategy will improve alternative-phrasing performance without reducing golden-set accuracy?

\- Would carefully adjusting chunk boundaries improve retrieval for overlapping manager-policy content?

\- How should retrieval thresholds be selected for a real HR pilot?

\- How much additional evaluation data is needed before considering retrieval changes reliable?

\- How can semantic relevance be evaluated consistently alongside exact-chunk recall?



\## 5. What I would do next



\- Expand the diagnostic set with more realistic employee and manager questions.

\- Review overlapping manager-policy chunks without weakening policy restrictions.

\- Test one ranking improvement at a time.

\- Re-run both evaluation sets after each change.

\- Evaluate semantic relevance when the exact expected chunk is not retrieved.

\- Continue permission and security regression testing.



\## 6. Overall reflection



Day 26 helped me understand that a retrieval system should be evaluated using measurable evidence rather than assumptions.



The corrected golden set achieved 100% recall@5, while the diagnostic set achieved 90% recall@5. Investigation of the manager-access questions showed that exact-chunk misses can still retrieve equivalent policy information from other documents.



The hybrid experiment did not improve the results, so I restored the stable vector-only implementation.



The next priority is improving retrieval for alternative question wording while preserving security, policy consistency, and answer quality.

