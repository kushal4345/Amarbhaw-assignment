import logging
import numpy as np
from src.core.config import EMBEDDING_MODEL_NAME

logger = logging.getLogger(__name__)

class LocalEmbeddingGenerator:
    def __init__(self, model_name: str = EMBEDDING_MODEL_NAME):
        self.model_name = model_name
        self.embed_dim = 384
        self.fastembed_model = None
        
        try:
            from fastembed import TextEmbedding
            # Initialize fastembed TextEmbedding (uses ONNX runtime on CPU)
            logger.info(f"Loading local embedding model: {model_name}...")
            self.fastembed_model = TextEmbedding(model_name=model_name)
            logger.info("Local embedding model loaded successfully.")
        except Exception as e:
            logger.warning(f"Could not load FastEmbed model: {e}. Falling back to internal dense vectorizer.")
            self.fastembed_model = None

    def embed_documents(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.zeros((0, self.embed_dim), dtype=np.float32)

        if self.fastembed_model is not None:
            try:
                embeddings_gen = self.fastembed_model.embed(texts)
                embeddings = np.array(list(embeddings_gen), dtype=np.float32)
                # Normalize vectors for cosine similarity with IndexFlatIP
                norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
                norms[norms == 0] = 1.0
                return embeddings / norms
            except Exception as e:
                logger.error(f"FastEmbed embedding generation failed: {e}. Using fallback.")

        # Resilient fallback: word-hashing dense normalized representation
        return self._fallback_embed(texts)

    def embed_query(self, query: str) -> np.ndarray:
        return self.embed_documents([query])[0:1]

    def _fallback_embed(self, texts: list[str]) -> np.ndarray:
        """
        Deterministic word-token dense vector fallback with fixed dimension.
        Ensures 100% offline availability in any constrained execution environment.
        """
        arr = np.zeros((len(texts), self.embed_dim), dtype=np.float32)
        for i, text in enumerate(texts):
            words = text.lower().split()
            if not words:
                arr[i, 0] = 1.0
                continue
            for w in words:
                idx = hash(w) % self.embed_dim
                arr[i, idx] += 1.0
            norm = np.linalg.norm(arr[i])
            if norm > 0:
                arr[i] /= norm
            else:
                arr[i, 0] = 1.0
        return arr
