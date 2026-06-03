from __future__ import annotations

from ..config import load_settings
from ..documents import filter_documents


def main() -> None:
    settings = load_settings()
    documents = filter_documents(settings.docs_dir)
    print(f"Documents: {len(documents)}")
    for document in documents:
        print(f"- {document.source} ({document.file_type}): {len(document.text)} chars")
        preview = document.text[:500].replace("\n", " ")
        print(f"  Preview: {preview}")


if __name__ == "__main__":
    main()
