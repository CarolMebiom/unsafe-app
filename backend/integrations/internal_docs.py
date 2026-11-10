from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]


def read_internal_document(document_name: str) -> str:
    """Pretend this filesystem adapter is an internal document server."""
    target = (BACKEND_ROOT / document_name).resolve()
    if BACKEND_ROOT not in target.parents:
        raise ValueError("Document is outside the demo integration root")
    return target.read_text(encoding="utf-8")
