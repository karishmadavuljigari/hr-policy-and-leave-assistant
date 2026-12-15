\# Day 26 – HR Assistant Pilot Risk Register



\*\*Project:\*\* HR Policy and Leave Assistant  

\*\*Purpose:\*\* Identify, assess, and manage risks before a controlled pilot.



\## Risk assessment scale



\- Likelihood: Low / Medium / High

\- Impact: Low / Medium / High

\- Residual risk: Low / Medium / High, assessed after mitigation.

\- Owners are responsible for monitoring and coordinating mitigation.

\- Customer decisions must be confirmed before pilot launch where applicable.



\## Pilot risk register



| ID | Risk | Likelihood | Impact | Owner | Mitigation | Residual Risk and Rationale | Customer Decision Required | Decision / Responsible Stakeholder |

|---|---|---|---|---|---|---|---|---|

| R01 | Assistant provides an incorrect HR policy answer | Medium | High | HR Policy Owner | Ground answers in approved policy documents and verify citations. | \*\*Medium\*\* – Grounding and citations reduce unsupported answers, but AI responses can still be incorrect. | Yes | Approve the authoritative policy sources and acceptable answer boundaries. \*\*Stakeholder:\*\* HR Policy Owner. |

| R02 | Employee accesses manager-only information | Low | High | Security Lead | Enforce role-based retrieval and test employee/manager permissions. | \*\*Medium\*\* – Access controls reduce exposure, but configuration errors and permission changes remain possible. | Yes | Approve the employee, manager, and HR access-role matrix. \*\*Stakeholder:\*\* Customer Security Lead. |

| R03 | Sensitive employee information is exposed in logs | Medium | High | Data Protection Lead | Redact personal data and restrict log access. | \*\*Medium\*\* – Redaction and restricted access reduce exposure, but accidental logging and unauthorized access remain possible. | Yes | Approve permitted log data, retention periods, and authorized log viewers. \*\*Stakeholder:\*\* Data Protection Lead. |

| R04 | Outdated policy documents are retrieved | Medium | High | HR Policy Owner | Maintain document versions, effective dates, and approval status. | \*\*Medium\*\* – Version controls reduce outdated retrieval, but delayed policy updates remain possible. | Yes | Confirm the authoritative policy repository and the person responsible for approving updates. \*\*Stakeholder:\*\* HR Policy Owner. |

| R05 | Retrieval fails for alternative question wording | Medium | Medium | AI Engineer | Monitor recall metrics and test alternative phrasings. | \*\*Medium\*\* – Evaluation and testing improve retrieval, but unfamiliar wording may still produce incomplete results. | Yes | Approve the minimum acceptable retrieval quality for pilot use. \*\*Stakeholder:\*\* HR Policy Owner, with AI Engineer support. |

| R06 | Leave request is submitted with incorrect information | Medium | High | HR Operations Owner | Validate required fields and show a confirmation before submission. | \*\*Medium\*\* – Validation and confirmation reduce mistakes, but users can still enter incorrect information. | Yes | Approve required leave-request fields and the confirmation process. \*\*Stakeholder:\*\* HR Operations Owner. |

| R07 | Workflow or n8n integration becomes unavailable | Medium | Medium | Integration Engineer | Monitor workflow health and provide a documented manual fallback. | \*\*Low\*\* – Monitoring and manual fallback reduce disruption, although temporary processing delays remain possible. | Yes | Approve the manual leave-request fallback process and acceptable outage response time. \*\*Stakeholder:\*\* HR Operations Owner. |

| R08 | Unauthorised users access the API | Low | High | Security Lead | Require authentication, validate tokens, and protect secrets. | \*\*Medium\*\* – Authentication and token validation reduce unauthorized access, but credential compromise and configuration errors remain possible. | Yes | Approve identity-provider, access-provisioning, and account-revocation requirements. \*\*Stakeholder:\*\* Customer Security Lead. |

| R09 | Database outage interrupts the assistant | Medium | High | Platform Engineer | Monitor database availability and maintain tested backups. | \*\*Medium\*\* – Backups and monitoring support recovery, but outages and data restoration delays remain possible. | Yes | Approve acceptable recovery time and data-loss limits for the pilot. \*\*Stakeholder:\*\* Customer IT / Platform Owner. |

| R10 | Human approval is bypassed for sensitive actions | Low | High | HR Operations Owner | Enforce approval gates and audit approval decisions. | \*\*Low\*\* – Mandatory approval gates reduce bypass risk, provided authorization and audit controls remain effective. | Yes | Confirm who is authorized to approve or reject leave requests and other controlled actions. \*\*Stakeholder:\*\* HR Operations Owner. |

| R11 | Employees misunderstand AI-generated guidance as official HR decisions | Medium | High | HR Communications Owner | Display clear AI limitations and direct employees to HR for final decisions. | \*\*Medium\*\* – Clear disclaimers reduce misunderstanding, but employees may still rely on AI guidance as a final decision. | Yes | Approve employee-facing AI disclaimers and escalation wording. \*\*Stakeholder:\*\* HR Communications Owner. |

| R12 | Pilot users report issues that are not tracked or resolved | Medium | Medium | Pilot Coordinator | Maintain an issue log, assign owners, and review issues regularly. | \*\*Low\*\* – Assigned owners and regular reviews improve issue tracking, although delayed reporting or resolution remains possible. | Yes | Approve the pilot issue-escalation process and response expectations. \*\*Stakeholder:\*\* Customer Pilot Sponsor / Pilot Coordinator. |



\## Pilot monitoring and escalation



\- Review high-impact risks before pilot launch.

\- Review open risks during weekly pilot check-ins.

\- Record incidents, owners, mitigation actions, and resolution dates.

\- Escalate any suspected data exposure or permission failure immediately.

\- Track and document customer decisions before pilot launch.

\- Reassess residual risks whenever a mitigation fails or a significant incident occurs.

\- Do not expand the pilot until critical security and approval issues are resolved.



\## Pilot go/no-go conditions



1\. Employee and manager permissions pass testing.

2\. Sensitive information is not exposed through logs.

3\. Human approval remains mandatory for controlled actions.

4\. Approved policy documents are current.

5\. A manual fallback exists for workflow or database outages.

6\. Required customer decisions are documented and approved.

7\. High-impact residual risks have been reviewed and accepted by the appropriate customer stakeholders.

