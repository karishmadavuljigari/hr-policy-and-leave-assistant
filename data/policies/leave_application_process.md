# Leave Application Process



**Department:** Human Resources

**Policy Owner:** Human Resources Department



## 1. Purpose



This document defines the standard procedure employees must follow when requesting leave through the organisation's HR system.



It establishes a consistent process for submitting, validating, reviewing, approving, and tracking leave requests.



## 2. Scope



This procedure applies to earned leave, sick leave, and casual leave.



All employees and managers must follow this procedure when submitting or reviewing leave requests.



## 3. Available Leave Types



Employees may request the following leave types:



| Leave type | Annual allocation |

|---|---:|

| Earned leave | 20 days |

| Sick leave | 10 days |

| Casual leave | 8 days |



The employee's individual available balance is maintained in the HR system.



The relevant leave-specific policy determines eligibility, notice requirements, and other conditions.



## 4. Before Submitting a Request



Before submitting a leave request, employees should:



1. Check their available balance for the selected leave type.

2. Confirm the intended start and end dates.

3. Review the notice requirements in the relevant leave policy.

4. Consider team responsibilities and planned work commitments.



Employees must provide accurate information when submitting a request.



## 5. Information Required for a Leave Request



Every leave request must include:



- Employee identity.

- Leave type.

- Start date.

- End date.

- Reason for the request.



The system identifies the employee's assigned manager from the employee records.



Employees must not select an unrelated manager to approve their requests.



## 6. System Validation



When an employee submits a request, the HR system performs the following checks:



1. Confirms that the employee is active and authorised to submit a request.

2. Confirms that the selected leave type is supported.

3. Checks that the start date is not after the end date.

4. Calculates the requested number of working days.

5. Checks the employee's available balance.

6. Checks applicable notice requirements.

7. Checks for overlapping pending or approved leave requests.



If a required validation fails, the system must explain why the request cannot proceed.



A request must not be created as pending when mandatory validation fails.



## 7. Request Submission



If all mandatory validations pass, the system creates a leave request with the status **PENDING**.



The system records:



- Request identifier.

- Employee identifier.

- Assigned manager identifier.

- Leave type.

- Start and end dates.

- Number of requested leave days.

- Reason.

- Submission timestamp.

- Current request status.



The employee must receive confirmation that the request has been submitted.



A pending request is not an approved leave request.



## 8. Manager Notification



After successful submission, the assigned manager must be notified that a leave request requires review.



The notification should contain the information needed to review the request, without exposing unnecessary confidential employee information.



If the notification workflow fails, the leave request must remain pending. The system must record the workflow failure so that it can be investigated or retried.



## 9. Manager Decision



The assigned direct manager reviews the pending request.



The manager may choose one of two decisions:



**Approve**



- The manager approves the request.

- The system changes the status to APPROVED.

- The approved number of days is deducted from the employee's corresponding leave balance.

- The system records the decision-maker and decision timestamp.



**Reject**



- The manager rejects the request.

- A rejection reason is mandatory.

- The system changes the status to REJECTED.

- The employee's available leave balance remains unchanged.

- The system records the decision-maker, decision timestamp, and rejection reason.



Only an authorised manager responsible for the employee may make this decision.



## 10. Leave Balance Rules



Leave balances must be updated only when a request is approved.



The following rules apply:



| Request status | Balance deduction |

|---|---|

| PENDING | No deduction |

| APPROVED | Deduct approved days |

| REJECTED | No deduction |



The system must prevent the same request from being approved and deducted more than once.



If a request cannot be approved because the balance is no longer sufficient, the system must not deduct a negative or incorrect balance.



## 11. Employee Request Tracking



Employees must be able to check the status of their own leave requests.



The system should display:



- Request identifier.

- Leave type.

- Requested dates.

- Number of requested days.

- Current status.

- Decision information, when available.

- Rejection reason, when applicable.



Employees must not be able to view another employee's private leave requests.



## 12. Manager Access Restrictions



Managers may review leave requests belonging only to their authorised direct reports.



Managers must not approve or reject requests belonging to employees outside their reporting responsibility.



The system must verify manager authorisation on the backend for every decision.



Selecting a manager role in the user interface alone must not grant approval permission.



## 13. Audit and Record Keeping



The HR system must maintain an audit record for important leave-request activities.



Audit records should include:



- Request submission.

- Manager approval or rejection.

- Decision reason, where applicable.

- Employee and manager identifiers.

- Action timestamp.

- Relevant request identifier.



Audit records must support investigation of who performed an action and when it occurred.



## 14. Error Handling



If a request cannot be submitted, approved, or rejected because of a system problem, the user must receive a clear error message.



The system must not report an action as successful when the database transaction has failed.



If an approval operation fails, the request status, leave balance, and audit record must remain consistent.



## 15. Human Approval Requirement



The HR assistant may help employees understand policies, check leave balances, and prepare leave requests.



However, the AI assistant must never independently approve or reject leave.



Every leave decision requires an authorised human manager.



No leave balance deduction may occur before the manager's approval is successfully recorded.



## 16. Policy Ownership and Review



The Human Resources department is responsible for maintaining this procedure.



Changes to the leave application process must be reviewed and communicated by Human Resources.



**End of Procedure**
