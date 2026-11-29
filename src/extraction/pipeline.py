import hashlib
import logging
from pathlib import Path
from sqlalchemy.orm import Session
from src.core.models import Document, DocumentChunk, AuditLog
from src.extraction.pdf_extractor import PDFExtractor
from src.extraction.excel_extractor import ExcelExtractor
from src.extraction.email_parser import EmailParser
from src.extraction.chunker import DocumentChunker
from src.retrieval.vector_store import FaissVectorStore

logger = logging.getLogger(__name__)

class IngestionPipeline:
    def __init__(self, db: Session, vector_store: FaissVectorStore = None):
        self.db = db
        self.vector_store = vector_store or FaissVectorStore()
        self.pdf_extractor = PDFExtractor()
        self.excel_extractor = ExcelExtractor()
        self.email_parser = EmailParser()
        self.chunker = DocumentChunker()

    def compute_sha256(self, file_path: str) -> str:
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()

    def detect_doc_type(self, filename: str) -> str:
        lower = filename.lower()
        if "tender" in lower or "nit" in lower:
            return "TENDER"
        elif "contract" in lower or "agreement" in lower:
            return "CONTRACT"
        elif "boq" in lower or "quantity" in lower or "bill" in lower:
            return "BOQ"
        elif "dpr" in lower or "progress" in lower:
            return "DPR"
        elif lower.endswith(".eml") or lower.endswith(".msg"):
            return "EMAIL"
        return "GENERAL"

    def process_file(self, file_path: str, project_id: str = None) -> dict:
        """
        Processes and indexes any supported file (PDF, XLSX, XLS, EML, TXT).
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        file_hash = self.compute_sha256(file_path)
        existing_doc = self.db.query(Document).filter_by(file_hash=file_hash).first()
        if existing_doc:
            logger.info(f"File {path.name} already processed (Doc ID: {existing_doc.id}). Skipping re-ingestion.")
            return {
                "status": "ALREADY_EXISTS",
                "document_id": existing_doc.id,
                "filename": existing_doc.filename,
                "chunks_count": len(existing_doc.chunks)
            }

        filename = path.name
        doc_type = self.detect_doc_type(filename)
        ext = path.suffix.lower()

        chunks = []
        page_count = 1

        if ext == ".pdf":
            pages_data = self.pdf_extractor.extract(file_path)
            page_count = len(pages_data)
            doc_id = f"doc-{file_hash[:10]}"
            chunks = self.chunker.create_chunks_from_pdf(doc_id, pages_data)

        elif ext in [".xlsx", ".xls"]:
            sheets_data = self.excel_extractor.extract(file_path)
            page_count = len(sheets_data)
            doc_id = f"doc-{file_hash[:10]}"
            chunks = self.chunker.create_chunks_from_excel(doc_id, sheets_data)

        elif ext in [".eml", ".msg", ".txt"]:
            if ext == ".txt":
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    txt_content = f.read()
                email_data = {
                    "subject": filename,
                    "sender": "Local User",
                    "recipients": "APPL Engineering",
                    "date": "N/A",
                    "body": txt_content,
                    "formatted_text": txt_content
                }
            else:
                email_data = self.email_parser.extract(file_path)
            
            doc_id = f"doc-{file_hash[:10]}"
            chunks = self.chunker.create_chunks_from_email(doc_id, email_data)
            doc_type = "EMAIL" if ext != ".txt" else doc_type
        else:
            raise ValueError(f"Unsupported file format: {ext}")

        # 1. Create Document record in DB
        doc = Document(
            id=doc_id,
            project_id=project_id,
            filename=filename,
            file_path=str(path.resolve()),
            doc_type=doc_type,
            file_hash=file_hash,
            page_count=page_count,
            status="INDEXED"
        )
        self.db.add(doc)

        # 2. Add Chunks to DB
        for c in chunks:
            db_chunk = DocumentChunk(
                id=c["id"],
                document_id=doc_id,
                page_number=c.get("page_number"),
                sheet_name=c.get("sheet_name"),
                cell_range=c.get("cell_range"),
                section=c.get("section"),
                chunk_text=c["chunk_text"]
            )
            self.db.add(db_chunk)

        # 3. Add to FAISS Vector Store
        self.vector_store.add_chunks(chunks, filename=filename, project_id=project_id)

        # 4. Audit Log
        audit = AuditLog(
            event_type="INGESTION",
            details=f"Ingested {filename} ({doc_type}) with {len(chunks)} chunks across {page_count} pages/sheets.",
            status="SUCCESS"
        )
        self.db.add(audit)
        self.db.commit()

        logger.info(f"Successfully ingested {filename} with {len(chunks)} chunks.")
        return {
            "status": "SUCCESS",
            "document_id": doc_id,
            "filename": filename,
            "chunks_count": len(chunks),
            "doc_type": doc_type
        }
