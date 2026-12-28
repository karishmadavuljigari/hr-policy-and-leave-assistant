\# Day 34 – Prompt Caching Design Note



\## Current implementation



The HR assistant prepares a stable prompt prefix containing reusable instructions and policy-answering context.



This separates reusable instructions from request-specific content.



\## Expected benefit



A stable prefix makes future provider-side context caching easier to introduce and may reduce repeated prompt processing.



\## Current limitation



Provider-side prompt caching is not currently enabled or demonstrated.



The project must not claim actual cached-token savings without evidence from the provider's caching API and usage metadata.



\## Future implementation



1\. Check provider support and model eligibility.

2\. Create cached context with an appropriate expiration.

3\. Reuse cached context across eligible requests.

4\. Record cached-token usage.

5\. Compare cached and uncached request costs.

6\. Add tests for cache expiration and failure handling.



\## Conclusion



The current implementation provides prompt-prefix preparation, not active provider-side prompt caching. This distinction is reflected in the Day34 cost report.
