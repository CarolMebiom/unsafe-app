import sqlite3

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from backend.database import get_db

router = APIRouter(prefix="/api/admin", tags=["admin"])


class CreditUpdate(BaseModel):
    credit_balance: float | None = None
    amount_owed: float | None = None


@router.patch("/users/{user_id}/credit")
def update_credit(
    user_id: int,
    payload: CreditUpdate,
    db: sqlite3.Connection = Depends(get_db),
) -> dict:
    # VULN-DEMO CWE-862/CWE-639: no authentication or authorization.
    current = db.execute(
        "SELECT credit_balance, amount_owed FROM credit_accounts WHERE user_id = ?",
        (user_id,),
    ).fetchone()
    if not current:
        raise HTTPException(status_code=404, detail="Account not found")
    balance = payload.credit_balance if payload.credit_balance is not None else current[0]
    owed = payload.amount_owed if payload.amount_owed is not None else current[1]
    db.execute(
        "UPDATE credit_accounts SET credit_balance = ?, amount_owed = ?, "
        "updated_at = CURRENT_TIMESTAMP WHERE user_id = ?",
        (balance, owed, user_id),
    )
    db.commit()
    return {"user_id": user_id, "credit_balance": balance, "amount_owed": owed}
