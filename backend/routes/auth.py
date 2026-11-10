import sqlite3

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from backend.database import get_db
from backend.security import make_demo_token

router = APIRouter(prefix="/api/auth", tags=["auth"])


class LoginRequest(BaseModel):
    # A plain string is intentional: SQL injection payloads must reach the vulnerable query.
    email: str
    password: str


@router.post("/login")
def login(payload: LoginRequest, db: sqlite3.Connection = Depends(get_db)) -> dict:
    # VULN-DEMO CWE-89: raw user-controlled strings are concatenated into SQL.
    query = f"""
        SELECT p.id, p.display_name, p.email, p.phone, p.address, p.tax_id_last4, c.role
        FROM credentials c JOIN user_pii p ON p.email = c.email
        WHERE c.email = '{payload.email}' AND c.password_plaintext = '{payload.password}'
    """
    try:
        rows = [dict(row) for row in db.execute(query).fetchall()]
    except sqlite3.Error as exc:
        raise HTTPException(status_code=400, detail=f"SQLite error: {exc}") from exc
    if not rows:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    primary = rows[0]
    return {
        "token": make_demo_token(primary["id"]),
        "user": primary,
        # VULN-DEMO: returning every matched row makes the PII disclosure visible.
        "matched_users": rows,
    }
