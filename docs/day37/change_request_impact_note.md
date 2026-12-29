# Day 37 - Change Request Impact Assessment



**Date:** 29 December 2026



**Request type:** Hypothetical training scenario



**Actual mentor request:** Not received.



## 1. Proposed Change



Extend the existing sensitive-message screening to detect:



- Customer names

- Physical addresses

- Contract identifiers



The purpose is to prevent additional customer-sensitive information from reaching the AI model.



## 2. Current Situation



The current implementation detects:



- Email addresses

- Phone numbers

- Valid payment-card patterns



Customer names, physical addresses and contract identifiers are not currently covered.



## 3. Impact Assessment



### Scope



This introduces three additional sensitive-data detection categories.



### Time



Additional implementation, test-case creation, integration testing and regression testing are required.



The exact effort has not yet been estimated.



### Risk



- False positives may block legitimate messages.

- False negatives may allow sensitive information through.

- Detection rules need representative synthetic test cases.

- Existing screening behaviour must remain functional.



### Cost



Additional development and testing effort may increase delivery cost.



A reliable cost estimate requires an agreed implementation scope and effort estimate.



## 4. Recommendation



Do not promise immediate inclusion in the current pilot without estimating implementation and testing effort.



## 5. Options



**Option 1 - Defer to the next phase**



Keep the existing pilot scope unchanged and implement the additional detection categories in a later phase.



**Option 2 - Swap scope in the current phase**



Include the new detection categories now only if feasible, while moving an agreed lower-priority deliverable to the next phase.



Essential security testing must not be removed.



## 6. Decision Status



- Actual customer decision: Pending.

- Actual mentor feedback: Not received.

- Decision-maker: Not identified.

- Implementation: Not started.

- Revised delivery date: To be agreed.



This is a training assessment, not an approved customer change request.

