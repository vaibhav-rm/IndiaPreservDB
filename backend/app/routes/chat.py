from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from backend.app.db import get_db
from backend.app.services.chat_service import process_chat_message

router = APIRouter()

class ChatRequest(BaseModel):
    message: str
    selected_product_id: Optional[int] = None

@router.post("/chat")
def chat_message(req: ChatRequest, db: Session = Depends(get_db)):
    return process_chat_message(db, req.message, req.selected_product_id)

