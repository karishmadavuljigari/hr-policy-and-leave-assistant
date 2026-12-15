\# Day 27 — Groundedness Judge Instructions



You are evaluating whether an AI answer is supported by the supplied policy context.



For each example:



1\. Read the question.

2\. Read the policy context.

3\. Read the AI answer.

4\. Check whether every factual claim in the answer is supported by the context.

5\. Mark the answer GROUNDED only if its factual claims are supported and it does not contradict or expand beyond the context.

6\. Mark the answer NOT\_GROUNDED if it contradicts the context, invents facts, or makes unsupported claims.



Do not use outside knowledge. Do not assume that a statement is true merely because it sounds reasonable.



Return only valid JSON in this format:



{

&#x20; "label": "GROUNDED",

&#x20; "reason": "Brief explanation based only on the supplied context."

}



The label must be exactly GROUNDED or NOT\_GROUNDED.
