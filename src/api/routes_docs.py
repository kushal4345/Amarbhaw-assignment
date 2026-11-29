import shutil
from pathlib import Path
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from src.core.database import get_db
from src.core.models import Document, DocumentChunk
from src.core.config import DOCUMENTS_DIR
from src.extraction.pipeline import IngestionPipeline
from src.api.routes_chat import get_vector_store

router = APIRouter(prefix="/api/documents", tags=["documents"])

@router.get("")
def list_documents(db: Session = Depends(get_db)):
    docs = db.query(Document).order_by(Document.upload_timestamp.desc()).all()
    output = []
    for d in docs:
        output.append({
            "id": d.id,
            "project_id": d.project_id,
            "filename": d.filename,
            "doc_type": d.doc_type,
            "page_count": d.page_count,
            "status": d.status,
            "chunks_count": len(d.chunks),
            "upload_timestamp": d.upload_timestamp.strftime("%Y-%m-%d %H:%M:%S") if d.upload_timestamp else ""
        })
    return output

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    project_id: str = Form("PRJ-APPL-JODHPUR-50MW"),
    db: Session = Depends(get_db)
):
    DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
    file_path = DOCUMENTS_DIR / file.filename

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    vs = get_vector_store()
    pipeline = IngestionPipeline(db, vs)
    try:
        res = pipeline.process_file(str(file_path), project_id=project_id)
        return res
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
