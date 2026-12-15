\# Day 26 – Retrieval Failure Analysis



\## 1. Evaluation overview



The retrieval evaluation used two datasets:



\- Golden set: 40 questions with expected policy chunk IDs.

\- Diagnostic set: 20 additional questions using alternative wording.



\### Baseline metrics



| Metric | Golden set (40) | Diagnostic set (20) |

|---|---:|---:|

| Recall@1 | 82.5% | 65% |

| Recall@3 | 97.5% | 80% |

| Recall@5 | 100% | 90% |

| MRR@5 | 89.25% | 74.17% |



The golden-set metrics reflect the corrected G05 question, which now specifically asks how public holidays are excluded when calculating employee leave days.



\## 2. Failure classification method



Each diagnostic question was reviewed using its expected chunk ID and the actual retrieved chunk IDs.



The following categories were considered:



\- \*\*Phrasing:\*\* The wording of a question may not align well with the language used in the expected chunk.

\- \*\*Ranking:\*\* Relevant information exists in the retrieved results, but another chunk ranks higher.

\- \*\*Chunking:\*\* Relevant information may be split across chunks in a way that affects retrieval.

\- \*\*Missing document:\*\* The required information is absent from the indexed policy documents.

\- \*\*Permission filter:\*\* Role-based access restrictions prevent an otherwise valid retrieval.



A question whose expected chunk appears in the top five is treated as an exact-chunk ranking weakness or near-miss. A missing exact chunk does not automatically mean the retrieved policy information is incorrect.



\*\*Important evaluation limitation:\*\* The 20 diagnostic questions are investigation cases, not 20 independently confirmed retrieval failures. Their exact-chunk rankings were measured, and semantic relevance was additionally investigated for selected misses.



\## 3. Diagnostic question results



| Question | Expected chunk | Rank | Classification |

|---|---:|---:|---|

| D01 | 264 | 4 | Ranking |

| D02 | 280 | 1 | Successful |

| D03 | 208 | 1 | Successful |

| D04 | 293 | 1 | Successful |

| D05 | 184 | 2 | Ranking |

| D06 | 197 | 1 | Successful |

| D07 | 223 | 1 | Successful |

| D08 | 240 | 4 | Ranking |

| D09 | 253 | 1 | Successful |

| D10 | 268 | 1 | Successful |

| D11 | 304 | Not in top 5 | Exact-chunk ranking miss; semantic equivalent retrieved |

| D12 | 311 | 3 | Ranking |

| D13 | 326 | 1 | Successful |

| D14 | 342 | 1 | Successful |

| D15 | 346 | 1 | Successful |

| D16 | 347 | 1 | Successful |

| D17 | 340 | 2 | Ranking |

| D18 | 304 | Not in top 5 | Exact-chunk ranking miss; semantic equivalent retrieved |

| D19 | 181 | 1 | Successful |

| D20 | 292 | 1 | Successful |



\### Findings



\- 13 questions retrieved the expected chunk at rank 1.

\- 5 questions retrieved the expected chunk at ranks 2–5.

\- 2 questions did not retrieve the exact expected chunk in the top five.

\- Seven questions did not retrieve the expected chunk at rank 1.

\- No evidence currently confirms a missing policy document.

\- No evidence currently confirms that permission filtering caused these misses.

\- Selected exact-chunk misses were found to contain semantically relevant information in other retrieved chunks.



\## 4. Detailed analysis of the two top-five misses



\### D11 – Leave approval outside reporting responsibility



\- Expected chunk: 304

\- Expected chunk rank: Not in top 5

\- Top retrieved chunks: 187, 310, 230, 301, 183



The retrieved chunks discuss manager responsibilities, approval authority, and reporting relationships.



Further database inspection confirmed:



\- Chunk 187 (POL-001) states that managers must not approve requests outside their authorised reporting responsibility.

\- Chunk 230 (POL-004) states that managers may review requests only from authorised direct reports and that backend authorisation must be verified.

\- Chunk 304 (POL-010) contains the more detailed manager access and responsibility rules.



\*\*Likely cause:\*\* Ranking competition caused by overlapping policy content across multiple documents.



\*\*Classification:\*\* Exact-chunk ranking weakness, with semantically relevant information retrieved.



\### D18 – Visibility of team members' leave applications



\- Expected chunk: 304

\- Expected chunk rank: Not in top 5

\- Top retrieved chunks: 230, 229, 218, 237, 303

\- Extended inspection: Expected chunk 304 appeared at rank 7.



Chunk 230 directly discusses manager access restrictions for authorised direct reports. Chunk 304 provides the more detailed version of this restriction.



\*\*Likely cause:\*\* Ranking competition between overlapping policy chunks.



\*\*Classification:\*\* Exact-chunk ranking weakness, with semantically relevant information retrieved.



\### Investigation of overlapping policy content



Three database chunks were inspected:



| Chunk | Document | Section |

|---|---|---|

| 187 | POL-001 | Manager Responsibilities |

| 230 | POL-004 | Manager Access Restrictions |

| 304 | POL-010 | Manager Access and Responsibility |



All three contain overlapping rules about managers accessing or approving leave requests only for authorised direct reports.



Chunk 304 contains additional restrictions, including backend identity and reporting-relationship verification.



This overlap explains why vector retrieval may return chunk 187 or 230 instead of the expected chunk 304.



The policy restrictions were retained because they serve different document purposes and support important access-control safeguards.



\## 5. Investigation of the five failure categories



| Category | Investigation result |

|---|---|

| Phrasing | Demonstrated in G05. A more specific question retrieved the expected chunk at rank 1. |

| Ranking | Observed in D01, D05, D08, D11, D12, D17, and D18. |

| Chunking | No clear chunk-boundary defect identified in the inspected POL-007 and POL-010 sections. |

| Missing document | Not supported by evidence. All 12 policy documents were present, active, and effective. |

| Permission filter | No leakage observed in the employee-role retrieval checks performed. |



The permission investigation confirmed that the SQL retrieval query filters manager-only chunks before returning results to employees. This is evidence from the tested cases, not a complete security audit.



\## 6. Hybrid retrieval experiment



A hybrid retrieval approach combining vector similarity and keyword ranking was tested.



The experiment did not improve the diagnostic metrics and performed worse than the corrected vector-only golden-set baseline.



\### Golden set comparison



| Metric | Vector-only baseline | Hybrid |

|---|---:|---:|

| Recall@1 | 82.5% | 80% |

| Recall@3 | 97.5% | 95% |

| Recall@5 | 100% | 97.5% |

| MRR@5 | 89.25% | 86.75% |



\### Diagnostic set comparison



| Metric | Vector-only baseline | Hybrid |

|---|---:|---:|

| Recall@1 | 65% | 65% |

| Recall@3 | 80% | 80% |

| Recall@5 | 90% | 90% |

| MRR@5 | 74.17% | 74.17% |



The hybrid experiment was reverted. The original vector-only retrieval implementation was restored.



\## 7. Improvement decision



The evidence indicates that ranking competition between overlapping policy chunks and question phrasing are the main observed retrieval weaknesses.



The hybrid approach did not provide measurable improvement, so it was not retained.



The next improvement should focus on:



\- Reviewing overlapping policy content and its intended document purpose.

\- Testing alternative question phrasing.

\- Investigating ranking behaviour for similar chunks.

\- Preserving role-based access restrictions.

\- Measuring any future changes against both evaluation datasets.



No changes to permission filtering or policy restrictions are justified by the current evidence.



\## 8. Conclusion



The corrected 40-question golden set achieved:



\- Recall@1: 82.5%

\- Recall@3: 97.5%

\- Recall@5: 100%

\- MRR@5: 89.25%



The 20-question diagnostic set achieved:



\- Recall@1: 65%

\- Recall@3: 80%

\- Recall@5: 90%

\- MRR@5: 74.17%



The investigation identified exact-chunk ranking weaknesses, particularly where similar manager-access rules appear in multiple policy documents.



It also demonstrated that exact-chunk retrieval metrics do not always reflect semantic correctness: a different retrieved chunk may contain the same relevant policy rule.



The hybrid experiment did not improve performance, so the original vector-only implementation was retained.



The investigation provides a measured baseline and a clear direction for further retrieval improvements without weakening policy or access-control safeguards.

