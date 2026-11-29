import json
import logging
from pathlib import Path
import numpy as np
import faiss
from src.core.config import VECTOR_STORE_DIR
from src.retrieval.embeddings import LocalEmbeddingGenerator

logger = logging.getLogger(__name__)

class FaissVectorStore:
    def __init__(self, vector_dir: Path = VECTOR_STORE_DIR):
        self.vector_dir = vector_dir
        self.index_path = self.vector_dir / "index.faiss"
        self.meta_path = self.vector_dir / "metadata.json"
        self.embedder = LocalEmbeddingGenerator()
        self.dim = self.embedder.embed_dim

        self.index = None
        self.metadata = [] # List of dicts matching vector index positions
        self._load_or_create()

    def _load_or_create(self):
        if self.index_path.exists() and self.meta_path.exists():
            try:
                self.index = faiss.read_index(str(self.index_path))
                with open(self.meta_path, "r", encoding="utf-8") as f:
                    self.metadata = json.load(f)
                logger.info(f"Loaded existing FAISS index with {self.index.ntotal} vectors.")
                return
            except Exception as e:
                logger.error(f"Failed to load FAISS index: {e}. Reinitializing new index.")

        self.index = faiss.IndexFlatIP(self.dim)
        self.metadata = []

    def save(self):
        self.vector_dir.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self.index, str(self.index_path))
        with open(self.meta_path, "w", encoding="utf-8") as f:
            json.dump(self.metadata, f, indent=2, ensure_ascii=False)
        logger.info(f"FAISS index saved with {self.index.ntotal} entries.")

    def add_chunks(self, chunks: list[dict], filename: str, project_id: str = None):
        """
        Takes chunk dictionaries, computes embeddings, adds to FAISS index, and saves.
        """
        if not chunks:
            return

        texts = [c["chunk_text"] for c in chunks]
        embeddings = self.embedder.embed_documents(texts)

        start_idx = self.index.ntotal
        self.index.add(embeddings)

        for i, c in enumerate(chunks):
            meta_entry = {
                "vector_id": start_idx + i,
                "chunk_id": c["id"],
                "document_id": c["document_id"],
                "filename": filename,
                "project_id": project_id,
                "page_number": c.get("page_number"),
                "sheet_name": c.get("sheet_name"),
                "cell_range": c.get("cell_range"),
                "section": c.get("section"),
                "chunk_text": c["chunk_text"],
                "token_count": c.get("token_count", len(c["chunk_text"].split()))
            }
            self.metadata.append(meta_entry)

        self.save()
        logger.info(f"Added {len(chunks)} chunks to FAISS index for document: {filename}")

    def search(self, query: str, top_k: int = 5, project_id: str = None) -> list[dict]:
        """
        Searches FAISS for top_k most similar chunks.
        Returns list of metadata dicts with similarity 'score'.
        """
        if self.index.ntotal == 0:
            return []

        query_vector = self.embedder.embed_query(query)
        # Search extra if we need to filter by project_id
        search_k = min(self.index.ntotal, top_k * 3 if project_id else top_k)
        scores, indices = self.index.search(query_vector, search_k)

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(self.metadata):
                continue
            meta = self.metadata[idx].copy()
            meta["score"] = float(score)

            if project_id and meta.get("project_id") and meta["project_id"] != project_id:
                continue

            results.append(meta)
            if len(results) >= top_k:
                break

        return results
