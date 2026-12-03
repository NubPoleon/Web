from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, Session, relationship

SQLALCHEMY_DATABASE_URL = "sqlite:///./chat.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class DBSession(Base):
    __tablename__ = "sessions"
    id = Column(Integer, primary_key=True, index=True)
    messages = relationship("DBMessage", back_populates="session")

class DBMessage(Base):
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id"))
    role = Column(String)
    content = Column(String)
    session = relationship("DBSession", back_populates="messages")

Base.metadata.create_all(bind=engine)

class MessageCreate(BaseModel):
    session_id: int
    text: str

class MessageResponse(BaseModel):
    role: str
    content: str

app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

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

    user_msg = DBMessage(session_id=payload.session_id, role="user", content=payload.text)
    db.add(user_msg)
    db.commit()

    ai_text = f"Echo: {payload.text}"

    ai_msg = DBMessage(session_id=payload.session_id, role="assistant", content=ai_text)
    db.add(ai_msg)
    db.commit()

    return {"role": "assistant", "content": ai_text}

@app.get("/history/{session_id}")
def get_history(session_id: int, db: Session = Depends(get_db)):
    chat_session = db.query(DBSession).filter(DBSession.id == session_id).first()
    if not chat_session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    messages = db.query(DBMessage).filter(DBMessage.session_id == session_id).all()
    return [{"role": m.role, "content": m.content} for m in messages]