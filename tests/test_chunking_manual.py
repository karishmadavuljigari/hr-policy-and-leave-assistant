
from pathlib import Path

from app.rag.chunking_service import chunk_markdown

# Find all Markdown policy documents.
policy_folder = Path("data/policies")
policy_files = sorted(policy_folder.glob("*.md"))

print("\nHR POLICY CHUNKING TEST")
print("=======================")

# Confirm that policy documents exist.
assert len(policy_files) == 12, (
    f"Expected 12 policy documents, found {len(policy_files)}."
)

total_chunks = 0

# Process and validate every policy document.
for policy_file in policy_files:

    markdown_text = policy_file.read_text(encoding="utf-8")

    chunks = chunk_markdown(markdown_text)

    # Every policy must generate at least one chunk.
    assert len(chunks) > 0, (
        f"No chunks generated for {policy_file.name}."
    )

    # Every chunk must contain a section and content.
    assert all(
        chunk["section"] and chunk["content"].strip()
        for chunk in chunks
    ), f"Missing section or content in {policy_file.name}."

    # Chunk indexes must start at zero and remain sequential.
    assert [
        chunk["chunk_index"] for chunk in chunks
    ] == list(range(len(chunks))), (
        f"Invalid chunk indexes in {policy_file.name}."
    )

    total_chunks += len(chunks)

    print(
        f"PASS | {policy_file.name} | "
        f"{len(chunks)} chunks"
    )

print("\nSUMMARY")
print("-------")
print("Policy documents tested:", len(policy_files))
print("Total chunks generated:", total_chunks)
print("Result: All policy chunking checks passed!")
