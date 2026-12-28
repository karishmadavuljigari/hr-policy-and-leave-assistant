\# Day 34 – LLM Cost Control FAQ



\### 1. Why use an LLM gateway?



It centralizes model calls, cost tracking, budget enforcement, and fallback behavior.



\### 2. What happens when a user's daily budget is exhausted?



The gateway blocks further generation when it cannot reserve the required budget.



\### 3. What is the purpose of the kill switch?



It provides an emergency mechanism to disable LLM generation globally.



\### 4. Why use a fallback model?



A fallback provides an alternative when a retryable error occurs with the primary model.



\### 5. Are all errors retried?



No. Only retryable errors trigger fallback. Non-retryable errors are propagated.



\### 6. How is request cost estimated?



The gateway uses token usage and model-specific input and output rates.



\### 7. Why use a cheaper model for simple questions?



Simple questions may not need the more capable primary model, reducing estimated inference cost.



\### 8. Does the project use provider-side prompt caching?



Not currently. It prepares a stable prompt prefix, but actual provider-side caching is not active.



\### 9. Does the 100-question report make real Gemini calls?



No. It uses assumed token counts and the local cost calculator.



\### 10. Are the reported costs actual Free Tier charges?



No. They are paid-equivalent estimates used to compare model costs. Actual Free Tier billing may differ.
