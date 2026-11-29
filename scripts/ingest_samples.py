import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.core.database import SessionLocal
from src.extraction.pipeline import IngestionPipeline

def ingest_sample_documents():
    db = SessionLocal()
    pipeline = IngestionPipeline(db)
    sample_dir = Path(__file__).resolve().parent.parent / "sample_data"
    project_id = "PRJ-APPL-JODHPUR-50MW"

    docs_to_ingest = [
        sample_dir / "Contract_APPL_Jodhpur_Solar.pdf",
        sample_dir / "BOQ_Jodhpur_Solar.xlsx",
        sample_dir / "Vendor_Delivery_Schedule.eml"
    ]

    for doc_path in docs_to_ingest:
        if doc_path.exists():
            print(f"Ingesting: {doc_path.name}...")
            result = pipeline.process_file(str(doc_path), project_id=project_id)
            print(f"Result: {result}")

    # Test FAISS search
    print("\n--- Testing FAISS Vector Search ---")
    query = "What is the penalty for delay and liquidated damages?"
    search_results = pipeline.vector_store.search(query, top_k=2)
    print(f"Query: '{query}' -> Found {len(search_results)} chunks:")
    for r in search_results:
        print(f"\n[Score: {r['score']:.4f}] Document: {r['filename']} (Page: {r.get('page_number')}, Sheet: {r.get('sheet_name')}):")
        print(f"Excerpt: {r['chunk_text'][:200]}...")

    db.close()

if __name__ == "__main__":
    ingest_sample_documents()
