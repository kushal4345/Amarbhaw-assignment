from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from src.core.database import get_db
from src.orchestrator.orchestrator import DocumentAssistantOrchestrator
from src.retrieval.vector_store import FaissVectorStore

router = APIRouter(prefix="/api/chat", tags=["chat"])

# Shared vector store instance
_vector_store = None
def get_vector_store():
    global _vector_store
    if _vector_store is None:
        _vector_store = FaissVectorStore()
    return _vector_store

class ChatRequest(BaseModel):
    query: str
    project_id: str = "PRJ-APPL-JODHPUR-50MW"

@router.post("")
def chat_query(req: ChatRequest, db: Session = Depends(get_db)):
    vs = get_vector_store()
    orchestrator = DocumentAssistantOrchestrator(db, vs)
    result = orchestrator.query(req.query, req.project_id)
    return result
