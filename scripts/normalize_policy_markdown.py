
import re
from pathlib import Path

POLICY_FOLDER = Path("data/policies")

policy_files = list(POLICY_FOLDER.glob("*.md"))

if not policy_files:
    raise RuntimeError("No Markdown policy files were found.")

for policy_file in policy_files:
    original_text = policy_file.read_text(encoding="utf-8")

    # Preserve the original document before making changes.
    backup_file = policy_file.with_suffix(".md.bak")
    backup_file.write_text(original_text, encoding="utf-8")

    # Remove unnecessary escaping before Markdown punctuation.
    corrected_text = re.sub(r"\\([#*.-])", r"\1", original_text)

    policy_file.write_text(corrected_text, encoding="utf-8")

    print(f"Corrected: {policy_file.name}")

print(f"\nCompleted. Processed {len(policy_files)} policy documents.")
print("Original versions are saved as .md.bak files.")
