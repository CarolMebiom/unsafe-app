import sqlite3

from fastapi import APIRouter, Depends, HTTPException

from backend.database import get_db
from backend.security import current_user_id

router = APIRouter(prefix="/api", tags=["users"])


@router.get("/users/me")
def profile(
    user_id: int = Depends(current_user_id),
    db: sqlite3.Connection = Depends(get_db),
) -> dict:
    row = db.execute(
        "SELECT id, display_name, email, phone, address, tax_id_last4 "
        "FROM user_pii WHERE id = ?",
        (user_id,),
    ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="User not found")
    return dict(row)


@router.get("/accounts/me")
def account(
    user_id: int = Depends(current_user_id),
    db: sqlite3.Connection = Depends(get_db),
) -> dict:
    row = db.execute(
        "SELECT user_id, credit_balance, amount_owed, updated_at "
        "FROM credit_accounts WHERE user_id = ?",
        (user_id,),
    ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Account not found")
    return dict(row)
