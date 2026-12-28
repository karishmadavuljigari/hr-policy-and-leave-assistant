\# Day 36 — C2 Staff Chat Access Pilot Brief



\*\*Status:\*\* Draft — client confirmation and formal sign-off pending

\*\*Scenario:\*\* C2 Staff Chat Access

\*\*Project:\*\* HR Policy and Leave Assistant



\## 1. Confirmed so far



\- The mentor has accepted the proposed default-deny approach for unauthorized, unknown, expired and ineligible staff.

\- Existing application roles (`employee`, `manager`, `hr\_admin`) remain separate from staff categories (`employee`, `contractor`, `intern`).

\- The client staff directory is proposed as the authoritative source for staff eligibility.

\- If eligibility cannot be verified because the directory is unavailable, chatbot access will be denied temporarily.

\- The pilot will screen chat messages for detectable customer-sensitive information before they reach retrieval or LLM processing.



\## 2. Changing



\- This is a C2 Staff Chat Access pilot added to the existing HR assistant.

\- It introduces a staff eligibility check and an initial message-screening layer.

\- The current implementation is a local skeleton. A live client-directory integration is not yet available.



\## 3. Confirmed Requirements



| ID | Requirement | Acceptance test |

|---|---|---|

| C2-R01 | Deny unauthorized or unknown staff by default. | Unknown and unauthorized test identities receive access denied. |

| C2-R02 | Deny expired contractors. | Contractor is denied after the expiry date. |

| C2-R03 | Keep application roles separate from staff categories. | Eligibility category does not replace the application's authorization role. |

| C2-R04 | Fail closed when eligibility cannot be verified. | Directory timeout or error does not allow chatbot processing. |

| C2-R05 | Screen messages before retrieval or LLM processing. | Detectable sensitive test messages are blocked before downstream processing. |

| C2-R06 | Avoid storing original blocked messages in security logs. | Security records contain permitted metadata only, not message content. |



\*These are pilot requirements proposed from discovery and mentor-accepted decisions. Client confirmation is pending.\*



\## 4. Suggestions



\- Check eligibility on every chatbot request.

\- Allow access-request handling only through the client's approved staff process.

\- Record metadata-only security events for access decisions and blocked messages.

\- Use synthetic test data for all pilot validation.

\- Start with detectable email, phone and payment-card patterns. Add customer-name, address and contract-ID detection only after client-specific rules and test examples are agreed.



\## 5. Risks and Caveats



\- The real staff-directory API, authentication method and response contract are not yet available.

\- The current local implementation deliberately denies access because no directory adapter is connected.

\- Customer names, addresses and contract identifiers are not yet detected by the current screening code.

\- Pattern-based detection can produce false positives and false negatives.

\- Directory latency and availability must be measured during the pilot.

\- The pilot is not production-ready and must not be represented as a live client deployment.



\## 6. Pilot Success Metrics



| Metric | Proposed target | Measurement |

|---|---|---|

| Unauthorized access prevention | 100% | Denied unauthorized, unknown, expired and ineligible identities across agreed test cases. |

| Sensitive-message blocking | 100% | Agreed synthetic messages containing detectable sensitive data are blocked before LLM processing. |

| Eligibility-check reliability | At least 99% | Successful eligibility-check completion when the authoritative directory is available. |



\*\*All targets and measurement definitions require client confirmation.\*\*



\## 7. Out of Scope



\- Replacing the existing authentication system.

\- Changing existing application roles.

\- Automatically approving staff access requests.

\- Storing or processing real customer-sensitive data in the LLM.

\- Production rollout or a client-wide launch.

\- Claiming complete detection of all six sensitive-data categories before validation.



\## 8. Data and Access Needed



\- Synthetic staff directory records.

\- Synthetic chat messages covering the agreed sensitive-data categories.

\- Client confirmation of the authoritative directory and its owner.

\- Approved API documentation, authentication details and sandbox access.

\- Client-approved false-positive and false-negative test examples.



\## 9. Sponsor Acceptance



\*\*Client sponsor:\*\* Pending

\*\*Acceptance date:\*\* Pending

\*\*Formal approval:\*\* Pending



The pilot must not proceed to live client deployment until the client confirms the requirements, success metrics, data access and deployment scope.
