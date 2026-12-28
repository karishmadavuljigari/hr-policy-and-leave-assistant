\# Day 36 — C2 Staff Chat Access Technical Design



\*\*Status:\*\* Draft — client directory integration and client approval pending



\## 1. Problem statement



The client wants to restrict chatbot access to eligible staff and prevent customer-sensitive information from being sent to the LLM.



The existing HR assistant already authenticates users and applies application-role permissions. The C2 pilot adds a separate staff-eligibility check and a message-screening step.



\## 2. Users and permissions



| Staff category | Proposed pilot access |

|---|---|

| Employee | Allow when the authoritative directory confirms eligibility. |

| Contractor | Allow through the expiry date, inclusive, when the directory confirms eligibility. |

| Intern | Deny during the pilot. |

| Unknown or unauthorized staff | Deny by default. |



Application roles remain separate:



\- `employee`

\- `manager`

\- `hr\_admin`



Staff category must not replace or modify the application's authorization role.



\## 3. Data sources



| Data | Source | Purpose |

|---|---|---|

| Staff identity and eligibility | Client staff directory — pending integration | Verify chatbot access. |

| Staff category and expiry | Client staff directory — pending confirmation | Apply eligibility rules. |

| Chat message | Authenticated user's request | Screen before downstream processing. |

| Sensitive-data test examples | Synthetic C2 sample data | Validate detection safely. |

| Security event metadata | Application | Record access decisions and blocked-message categories without storing original message content. |



\## 4. Proposed request flow



1\. Staff member signs in using the existing authentication system.

2\. The chatbot API receives the authenticated request.

3\. The backend checks staff eligibility using the authoritative directory.

4\. If eligibility cannot be verified, the request is denied.

5\. If the staff member is ineligible, the request is denied.

6\. The backend screens the message for detectable customer-sensitive information.

7\. If sensitive information is detected, the request is blocked.

8\. Only a request that passes both checks continues to the existing policy or agent processing.

9\. Existing application-role authorization continues to apply.



\## 5. Request-flow diagram



```text

Staff member

&#x20;    |

&#x20;    v

Existing authentication

&#x20;    |

&#x20;    v

Chatbot API

&#x20;    |

&#x20;    v

Staff eligibility check

&#x20;    |

&#x20;    +---- Unknown / ineligible / unavailable

&#x20;    |                 |

&#x20;    |                 v

&#x20;    |              DENY

&#x20;    |

&#x20;    v

Message screening

&#x20;    |

&#x20;    +---- Sensitive data detected

&#x20;    |                 |

&#x20;    |                 v

&#x20;    |              BLOCK

&#x20;    |

&#x20;    v

Existing role authorization

&#x20;    |

&#x20;    v

Policy retrieval / agent

&#x20;    |

&#x20;    v

LLM processing when required

```



\## 6. Current implementation status



Implemented locally:



\- Staff eligibility model for employee, contractor and intern categories.

\- Default-deny validation when eligibility cannot be verified.

\- Contractor expiry-date validation.

\- Initial detection for email addresses, phone numbers and Luhn-valid payment-card numbers.

\- Eligibility and message-screening checks in `/agent/chat` and `/policies/ask`.

\- Unit and API security tests.



Not yet implemented:



\- Live client staff-directory adapter.

\- Client directory authentication and API contract.

\- Detection rules for customer names, addresses and contract identifiers.

\- Dedicated metadata-only security audit events for C2 decisions.

\- Client sandbox deployment and CI evidence.



\## 7. Security and privacy considerations



\- Never trust a staff category or eligibility value supplied by the frontend.

\- Do not allow directory errors or timeouts to grant access.

\- Do not send blocked messages to retrieval or the LLM.

\- Do not store original blocked messages or detected sensitive values in security logs.

\- Use synthetic data during development and pilot testing.

\- Preserve existing application-role checks.



\## 8. Deployment and rollback



The current implementation is a local skeleton only.



Before sandbox deployment:



\- Obtain the client's directory API contract and approved credentials.

\- Complete and test the agreed detection categories.

\- Verify logging and tracing do not retain sensitive message content.

\- Obtain client approval of the pilot brief and acceptance tests.

\- Run the full test suite and CI checks.



Rollback proposal:



\- Disable the C2 chatbot access integration using an approved configuration switch.

\- Restore the previously approved application version if required.

\- Keep chatbot access denied whenever eligibility cannot be verified.

\- Record the rollback and obtain client approval before re-enabling the pilot.



\*\*Approval status:\*\* Pending client review.
