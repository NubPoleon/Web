from fastapi import APIRouter, Depends, HTTPException
from schemas.chat import SessionResponse, NewSession, NewMessage, MessageResponse
from db import get_session
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, asc
from typing import List
from models.user_session import UserSession
from models.user_message import UserMessage
from llm_client import generate_reply

router = APIRouter(prefix="/chat", tags=["chat"])

async def _fetch_dialog_history(session_id: int, db: AsyncSession) -> list[dict]:
    """Возвращает историю сообщений для указанной сессии в формате для LLM."""
    query = (
        select(UserMessage)
        .where(UserMessage.session_id == session_id)
        .order_by(asc(UserMessage.id))
    )
    result = await db.execute(query)
    messages = result.scalars().all()
    return [{"role": msg.role, "content": msg.message} for msg in messages]


@router.post("/message", response_model=MessageResponse)
async def create_message(data: NewMessage, db: AsyncSession = Depends(get_session)):

    session = await db.get(UserSession, data.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    history = await _fetch_dialog_history(data.session_id, db)

    user_msg = UserMessage(
        session_id=data.session_id,
        role="user",
        message=data.message
    )
    db.add(user_msg)
    await db.commit()
    await db.refresh(user_msg)

    answer_text = await generate_reply(history, data.message)

    assistant_msg = UserMessage(
        session_id=data.session_id,
        role="assistant",
        message=answer_text
    )
    db.add(assistant_msg)
    await db.commit()
    await db.refresh(assistant_msg)

    return assistant_msg