from pathlib import Path

DOCUMENTS_DIR = Path(__file__).resolve().parent.parent / "documents"


def load_documents():
    documents = []
    for file_path in sorted(DOCUMENTS_DIR.glob("*.txt")):
        documents.append(
            {"filename": file_path.name, "text": file_path.read_text(encoding="utf-8")}
        )
    return documents