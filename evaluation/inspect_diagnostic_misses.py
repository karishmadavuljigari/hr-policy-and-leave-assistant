
from app.rag.retrieval_service import search_policy_chunks

questions = [
    "Can I approve leave for someone who does not report to me?",
    "Which team members' leave applications am I allowed to see?",
]

for question in questions:
    print("\nQUESTION:", question)

    results = search_policy_chunks(
        question=question,
        user_role="manager",
        limit=10,
    )

    for rank, chunk in enumerate(results, start=1):
        print(
            f"\nRank {rank} | Chunk {chunk['chunk_id']} "
            f"| {chunk['document_id']} | {chunk['section']}"
        )
        print(chunk["content"][:500])
