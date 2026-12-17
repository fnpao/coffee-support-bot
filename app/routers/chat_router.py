from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app import models
from app.schemas import (
    SessionResponse,
    MessageCreate,
    MessageResponse,
    ChatExchangeResponse,
)
from app.auth import get_current_user
from app.bot import get_bot_response

router = APIRouter(prefix="/chat", tags=["Чат с ботом"])


@router.post("/session", response_model=SessionResponse)
async def create_session(
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    new_session = models.ChatSession(user_id=current_user.id)
    db.add(new_session)
    await db.commit()
    await db.refresh(new_session)
    return new_session


@router.post("/message", response_model=ChatExchangeResponse)
async def send_message(
    msg_data: MessageCreate,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    result = await db.execute(
        select(models.ChatSession).where(models.ChatSession.id == msg_data.session_id)
    )
    session = result.scalar_one_or_none()

    if not session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")
    if session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Нет доступа к этой сессии")

    clean_text = msg_data.text.strip()
    user_msg = models.Message(session_id=session.id, sender="user", text=clean_text)
    db.add(user_msg)

    bot_reply_text = get_bot_response(clean_text)
    bot_msg = models.Message(session_id=session.id, sender="bot", text=bot_reply_text)
    db.add(bot_msg)

    await db.commit()
    await db.refresh(user_msg)
    await db.refresh(bot_msg)

    return {"user_message": user_msg, "bot_message": bot_msg}


@router.get("/history/{session_id}", response_model=List[MessageResponse])
async def get_history(
    session_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    result = await db.execute(
        select(models.ChatSession).where(models.ChatSession.id == session_id)
    )
    session = result.scalar_one_or_none()

    if not session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")
    if session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Доступ запрещен")

    msgs_result = await db.execute(
        select(models.Message)
        .where(models.Message.session_id == session_id)
        .order_by(models.Message.id.asc())
    )
    return msgs_result.scalars().all()
