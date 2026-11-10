import hashlib

from fastapi import APIRouter, Query

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
def health(
    deep: bool = False,
    rounds: int = Query(default=1_000_000, ge=1),
) -> dict:
    if deep:
        # VULN-DEMO CWE-400: attacker-controlled, synchronous CPU work with no rate limit.
        digest = hashlib.pbkdf2_hmac("sha256", b"health", b"demo", rounds).hex()[:12]
        return {"status": "ok", "check": "deep", "digest": digest, "rounds": rounds}
    return {"status": "ok", "check": "light"}
