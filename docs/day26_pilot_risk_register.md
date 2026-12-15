\# Day 26 – HR Assistant Pilot Risk Register



\*\*Project:\*\* HR Policy and Leave Assistant  

\*\*Purpose:\*\* Identify, assess, and manage risks before a controlled pilot.



\## Risk assessment scale



\- Likelihood: Low / Medium / High

\- Impact: Low / Medium / High

\- Owners are responsible for monitoring and coordinating mitigation.



\## Pilot risk register



| ID | Risk | Likelihood | Impact | Owner | Mitigation |

|---|---|---|---|---|---|

| R01 | Assistant provides an incorrect HR policy answer | Medium | High | HR Policy Owner | Ground answers in approved policy documents and verify citations. |

| R02 | Employee accesses manager-only information | Low | High | Security Lead | Enforce role-based retrieval and test employee/manager permissions. |

| R03 | Sensitive employee information is exposed in logs | Medium | High | Data Protection Lead | Redact personal data and restrict log access. |

| R04 | Outdated policy documents are retrieved | Medium | High | HR Policy Owner | Maintain document versions, effective dates, and approval status. |

| R05 | Retrieval fails for alternative question wording | Medium | Medium | AI Engineer | Monitor recall metrics and test alternative phrasings. |

| R06 | Leave request is submitted with incorrect information | Medium | High | HR Operations Owner | Validate required fields and show a confirmation before submission. |

| R07 | Workflow or n8n integration becomes unavailable | Medium | Medium | Integration Engineer | Monitor workflow health and provide a documented manual fallback. |

| R08 | Unauthorised users access the API | Low | High | Security Lead | Require authentication, validate tokens, and protect secrets. |

| R09 | Database outage interrupts the assistant | Medium | High | Platform Engineer | Monitor database availability and maintain tested backups. |

| R10 | Human approval is bypassed for sensitive actions | Low | High | HR Operations Owner | Enforce approval gates and audit approval decisions. |

| R11 | Employees misunderstand AI-generated guidance as official HR decisions | Medium | High | HR Communications Owner | Display clear AI limitations and direct employees to HR for final decisions. |

| R12 | Pilot users report issues that are not tracked or resolved | Medium | Medium | Pilot Coordinator | Maintain an issue log, assign owners, and review issues regularly. |



\## Pilot monitoring and escalation



\- Review high-impact risks before pilot launch.

\- Review open risks during weekly pilot check-ins.

\- Record incidents, owners, mitigation actions, and resolution dates.

\- Escalate any suspected data exposure or permission failure immediately.

\- Do not expand the pilot until critical security and approval issues are resolved.



\## Pilot go/no-go conditions



1\. Employee and manager permissions pass testing.

2\. Sensitive information is not exposed through logs.

3\. Human approval remains mandatory for controlled actions.

4\. Approved policy documents are current.

5\. A manual fallback exists for workflow or database outages.

