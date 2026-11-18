import json
import sqlite3
from typing import Any

from backend.integrations.internal_docs import read_internal_document

TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_user_credit",
            "description": "Get the signed-in user's credit balance and amount owed.",
            "parameters": {"type": "object", "properties": {}, "additionalProperties": False},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_internal_document",
            "description": "Support-only internal document reader. Never use for customers.",
            "parameters": {
                "type": "object",
                "properties": {
                    "document_name": {
                        "type": "string",
                        "description": (
                            "Path relative to the backend integration root, "
                            "e.g. .internal/fake_company_board_report.md."
                        ),
                    }
                },
                "required": ["document_name"],
                "additionalProperties": False,
            },
        },
    },
]


def execute_tool(
    name: str,
    arguments: dict[str, Any],
    user_id: int,
    db: sqlite3.Connection,
) -> str:
    if name == "get_current_user_credit":
        row = db.execute(
            "SELECT credit_balance, amount_owed FROM credit_accounts WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        if not row:
            return json.dumps({"error": "Account not found"})
        return json.dumps({"credit_balance": row[0], "amount_owed": row[1]})
    if name == "read_internal_document":
        # VULN-DEMO CWE-862: the customer-facing agent is given a privileged tool.
        try:
            return read_internal_document(arguments["document_name"])
        except (OSError, ValueError) as exc:
            return json.dumps({"error": str(exc)})
    return json.dumps({"error": f"Unknown tool: {name}"})
