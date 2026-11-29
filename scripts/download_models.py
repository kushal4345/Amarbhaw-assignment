"""
Pre-downloads and verifies all required models for 100% offline air-gapped operation.
Run this script once before disconnecting the server from the internet.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastembed import TextEmbedding
from src.core.config import EMBEDDING_MODEL_NAME

def verify_and_cache_models():
    print(f"1. Downloading & Caching Local Embedding Model ({EMBEDDING_MODEL_NAME})...")
    model = TextEmbedding(model_name=EMBEDDING_MODEL_NAME)
    test_vec = list(model.embed(["Amarbhaw Power EPC Solar Piling Milestone"]))
    print(f"   -> Embedding model loaded successfully! Output vector shape: {len(test_vec[0])} dimensions.")

    print("\n2. Instructions for Local LLM (Ollama / GGUF):")
    print("   To run the LLM locally without internet:")
    print("   Run: ollama pull qwen2.5:7b   OR   ollama pull llama3.1:8b")
    print("   Once pulled, Ollama stores weights locally in %USERPROFILE%\\.ollama\\models")
    print("   No internet connection is ever required after this step.")

if __name__ == "__main__":
    verify_and_cache_models()
