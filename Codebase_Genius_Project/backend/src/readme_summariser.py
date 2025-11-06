import os
from typing import Optional

POSSIBLE_READMES = ["README.md", "Readme.md", "readme.md", "README.rst", "README.txt"]


def find_readme(repo_root: str) -> Optional[str]:
    for c in POSSIBLE_READMES:
        p = os.path.join(repo_root, c)
        if os.path.exists(p):
            return p
    return None


def summarise_readme(repo_root: str, max_chars: int = 1200) -> str:
    path = find_readme(repo_root)
    if not path:
        return "No README found."
    try:
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
    except Exception:
        return "Failed to read README."

    text = text.strip()
    if len(text) <= max_chars:
        return text
    # naive summarization: keep first N chars and basic heuristics
    return text[:max_chars] + "\n\n... (truncated)"
