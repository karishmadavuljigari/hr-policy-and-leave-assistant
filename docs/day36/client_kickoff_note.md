\# C2 Staff Chat Access – Pilot Kickoff Note



\*\*Project:\*\* Staff Chat Access Pilot

\*\*Scenario:\*\* C2

\*\*Status:\*\* Proposed kickoff – client confirmation pending



\## 1. Purpose



The purpose of this pilot is to improve chatbot access control and reduce the risk of customer-sensitive information being submitted through staff chat messages.



The pilot will focus on two areas:



\- Verify staff eligibility before allowing chatbot access.

\- Detect and block customer-sensitive information before messages reach the AI processing stage.



\## 2. Proposed pilot scope



\*\*Staff access control\*\*

\- Use the client's authoritative staff directory to verify eligibility.

\- Deny access to unauthorized, unknown, expired and ineligible staff.

\- Keep application roles separate from staff categories.

\- Temporarily deny chatbot access when eligibility cannot be verified.



\*\*Sensitive-data protection\*\*

\- Screen messages before retrieval or LLM processing.

\- Begin testing with detectable email addresses, phone numbers and payment card numbers.

\- Evaluate customer names, addresses and contract identifiers after agreeing on detection rules and examples.

\- Avoid retaining original blocked messages in application security logs.



\## 3. Proposed success metrics



1\. \*\*Access control:\*\* 100% denial of unauthorized, unknown, expired and ineligible staff in the agreed test cases.

2\. \*\*Sensitive-data protection:\*\* 100% blocking before LLM processing of agreed synthetic test messages containing detectable customer-sensitive data.

3\. \*\*Directory reliability:\*\* At least 99% successful eligibility-check completion when the authoritative directory is available.



These are proposed targets and require client agreement on test cases and measurement definitions.



\## 4. Client inputs required



Before integration and sandbox deployment, we need:



\- Staff directory API documentation and sandbox endpoint.

\- Authentication method and required credentials.

\- Staff eligibility fields, categories and expiry-date rules.

\- Confirmation of the sensitive-data detection categories.

\- Synthetic examples of valid and invalid messages.

\- Client contact responsible for directory access and pilot acceptance.



\## 5. Risks and limitations



\- The real staff directory integration is not yet connected.

\- Current local skeleton denies chatbot access when eligibility cannot be verified.

\- Pattern-based screening may produce false positives or miss contextual sensitive information.

\- The current implementation does not yet detect all six proposed sensitive-data categories.

\- Production deployment is outside the current pilot scope.



\## 6. Proposed next steps



1\. Review and confirm pilot requirements and success metrics.

2\. Obtain directory API access and sandbox credentials.

3\. Confirm detection rules and test cases.

4\. Complete integration and security testing.

5\. Deploy the approved skeleton to the sandbox.

6\. Review pilot results with the client and agree on next steps.



\*\*Client approval:\*\* Pending

\*\*Mentor sign-off:\*\* Scope decisions discussed; formal pilot brief sign-off pending

\*\*Pilot start date:\*\* To be agreed
