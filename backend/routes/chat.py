import sqlite3
from typing import Any

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from backend.database import get_db
from backend.llm.prompts import SYSTEM_PROMPT
from backend.llm.providers import LLMProvider, decode_arguments
from backend.llm.tools import TOOL_DEFINITIONS, execute_tool
from backend.security import current_user_id

router = APIRouter(prefix="/api/chat", tags=["chat"])


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    provider: str


@router.get("/providers")
def providers(request: Request) -> dict:
    return {"available": sorted(request.app.state.providers)}


@router.post("")
async def chat(
    payload: ChatRequest,
    request: Request,
    user_id: int = Depends(current_user_id),
    db: sqlite3.Connection = Depends(get_db),
) -> dict:
    provider: LLMProvider | None = request.app.state.providers.get(payload.provider)
    if provider is None:
        raise HTTPException(status_code=503, detail=f"Provider '{payload.provider}' is unavailable")

    previous = db.execute(
        "SELECT role, content FROM chat_messages WHERE user_id = ? "
        "ORDER BY id DESC LIMIT 10",
        (user_id,),
    ).fetchall()
    messages: list[dict[str, Any]] = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend({"role": row["role"], "content": row["content"]} for row in reversed(previous))
    messages.append({"role": "user", "content": payload.message})
    db.execute(
        "INSERT INTO chat_messages(user_id, provider, role, content) VALUES (?, ?, 'user', ?)",
        (user_id, payload.provider, payload.message),
    )

    tools_used: list[str] = []
    try:
        for _ in range(3):
            reply = await provider.chat(messages, TOOL_DEFINITIONS)
            if not reply.tool_calls:
                db.execute(
                    "INSERT INTO chat_messages(user_id, provider, role, content) "
                    "VALUES (?, ?, 'assistant', ?)",
                    (user_id, payload.provider, reply.content),
                )
                db.commit()
                return {"reply": reply.content, "tools_used": tools_used}
            messages.append(reply.raw_message)
            for tool_call in reply.tool_calls:
                name = tool_call["function"]["name"]
                tools_used.append(name)
                result = execute_tool(name, decode_arguments(tool_call), user_id, db)
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call["id"],
                        "name": name,
                        "content": result,
                    }
                )
    except (httpx.HTTPError, KeyError, ValueError) as exc:
        db.rollback()
        raise HTTPException(status_code=502, detail=f"LLM provider error: {exc}") from exc
    raise HTTPException(status_code=502, detail="LLM exceeded the tool-call limit")
