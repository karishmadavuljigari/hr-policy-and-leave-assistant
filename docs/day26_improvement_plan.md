\# Day 26 – Retrieval Improvement Plan



\## 1. Current baseline



The retrieval system was evaluated using 40 golden-set questions and 20 alternative-phrasing diagnostic questions.



| Metric | Golden set (40) | Diagnostic set (20) |

|---|---:|---:|

| Recall@1 | 82.5% | 65% |

| Recall@3 | 97.5% | 80% |

| Recall@5 | 100% | 90% |

| MRR@5 | 89.25% | 74.17% |



The golden-set baseline reflects the corrected G05 question, which specifically asks how public holidays are excluded when calculating employee leave days.



\## 2. Main observations



\- Standard questions generally retrieve the expected policy chunks accurately.

\- Alternative wording reduces top-ranked exact-chunk retrieval accuracy.

\- Two diagnostic questions did not retrieve their expected chunk in the top five.

\- Further inspection showed that these two questions retrieved semantically relevant manager-policy content from other chunks.

\- Related manager-policy chunks compete for ranking because similar access restrictions appear in POL-001, POL-004, and POL-010.

\- The required policy information exists in the indexed documents.

\- No evidence currently justifies changing the permission filter.



\## 3. Experiment performed



A hybrid retrieval approach combining vector similarity and keyword ranking was tested.



\### Results



| Metric | Vector-only golden set | Hybrid golden set |

|---|---:|---:|

| Recall@1 | 82.5% | 80% |

| Recall@3 | 97.5% | 95% |

| Recall@5 | 100% | 97.5% |

| MRR@5 | 89.25% | 86.75% |



The diagnostic-set metrics remained unchanged:



| Metric | Vector-only | Hybrid |

|---|---:|---:|

| Recall@1 | 65% | 65% |

| Recall@3 | 80% | 80% |

| Recall@5 | 90% | 90% |

| MRR@5 | 74.17% | 74.17% |



\*\*Decision:\*\* Restore the original vector-only retrieval implementation because the hybrid approach did not improve the measured results.



\## 4. Improvement actions



| Priority | Action | Expected outcome | Owner |

|---|---|---|---|

| High | Review overlapping manager-policy chunks | Understand ranking competition | AI Engineer |

| High | Add more alternative-wording questions | Improve evaluation coverage | AI Engineer |

| Medium | Review chunk boundaries and section context | Identify possible retrieval weaknesses | AI Engineer |

| Medium | Evaluate ranking strategies on diagnostic questions | Improve top-ranked retrieval results | AI Engineer |

| High | Re-test employee and manager access controls after changes | Preserve information security | Security Lead |



Policy restrictions will be retained. Similar content across documents will not be removed solely to improve exact-chunk retrieval scores.



\## 5. Measurement plan



\- Run the same 40-question golden set after each retrieval change.

\- Run the same 20-question diagnostic set.

\- Compare recall@1, recall@3, recall@5, and MRR@5.

\- Review semantic relevance when the exact expected chunk is not retrieved.

\- Accept a change only when it provides measurable improvement without weakening permission controls.

\- Preserve the original baseline results for comparison.



\## 6. Success criteria



\- Maintain golden-set recall@5 at 100%.

\- Improve diagnostic recall@5 beyond 90%.

\- Improve diagnostic recall@1 beyond 65%.

\- Maintain or improve MRR@5 on both datasets.

\- Maintain all existing automated tests.

\- Maintain employee/manager permission separation.



\## 7. Current decision



Keep vector-only retrieval as the stable baseline.



Do not deploy the hybrid experiment because it performed worse on the golden set and did not improve the diagnostic results.



Continue targeted ranking analysis, alternative-phrasing evaluation, and semantic relevance checks before making another retrieval change.

