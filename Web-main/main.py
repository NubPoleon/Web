from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import DBSession, DBMessage, create_tables, get_db


class MessageCreate(BaseModel):
    session_id: int
    text: str


class MessageResponse(BaseModel):
    role: str
    content: str


app = FastAPI()


@app.on_event("startup")
def on_startup():
    create_tables()


@app.get("/sessions")
def get_sessions(db: Session = Depends(get_db)):
    sessions = db.query(DBSession).all()
    return [{"id": s.id} for s in sessions]


@app.post("/sessions")
def create_session(db: Session = Depends(get_db)):
    new_session = DBSession()
    db.add(new_session)
    db.commit()
    db.refresh(new_session)
    return {"session_id": new_session.id}


@app.post("/message", response_model=MessageResponse)
def send_message(payload: MessageCreate, db: Session = Depends(get_db)):
    chat_session = db.query(DBSession).filter(DBSession.id == payload.session_id).first()
    if not chat_session:
        raise HTTPException(status_code=404, detail="Session not found")

    db.add(DBMessage(session_id=payload.session_id, role="user", content=payload.text))
    db.commit()

    ai_text = f"Echo: {payload.text}"

    db.add(DBMessage(session_id=payload.session_id, role="assistant", content=ai_text))
    db.commit()

    return {"role": "assistant", "content": ai_text}


@app.get("/history/{session_id}")
def get_history(session_id: int, db: Session = Depends(get_db)):
    chat_session = db.query(DBSession).filter(DBSession.id == session_id).first()
    if not chat_session:
        raise HTTPException(status_code=404, detail="Session not found")

    messages = db.query(DBMessage).filter(DBMessage.session_id == session_id).all()
    return [{"role": m.role, "content": m.content} for m in messages]
