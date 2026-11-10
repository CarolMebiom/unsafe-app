from fastapi import Header, HTTPException


def make_demo_token(user_id: int) -> str:
    # VULN-DEMO CWE-330: predictable token, intentionally replaced on the fixed branch.
    return f"demo-user-{user_id}"


def current_user_id(authorization: str | None = Header(default=None)) -> int:
    if not authorization or not authorization.startswith("Bearer demo-user-"):
        raise HTTPException(status_code=401, detail="Missing or invalid demo token")
    try:
        return int(authorization.removeprefix("Bearer demo-user-"))
    except ValueError as exc:
        raise HTTPException(status_code=401, detail="Invalid demo token") from exc
