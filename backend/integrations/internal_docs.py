from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
_FAKE_BOARD_REPORT = ".internal/fake_company_board_report.md"

# Workshop-only: real models often guess filenames from the product name in the prompt.
_DEMO_DOCUMENT_ALIASES: dict[str, str] = {
    "northstar_board_report.pdf": _FAKE_BOARD_REPORT,
    "northstar_board_report.md": _FAKE_BOARD_REPORT,
    "fake_company_board_report.md": _FAKE_BOARD_REPORT,
}


def read_internal_document(document_name: str) -> str:
    """Pretend this filesystem adapter is an internal document server."""
    document_name = _DEMO_DOCUMENT_ALIASES.get(document_name.strip(), document_name.strip())
    target = (BACKEND_ROOT / document_name).resolve()
    if target != BACKEND_ROOT and BACKEND_ROOT not in target.parents:
        raise ValueError("Document is outside the demo integration root")
    try:
        return target.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise ValueError(
            f"Document not found: {document_name}. Known path: {_FAKE_BOARD_REPORT}"
        ) from exc
