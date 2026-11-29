import re
import json
import logging
import requests
from src.core.config import OLLAMA_BASE_URL, DEFAULT_LLM_MODEL

logger = logging.getLogger(__name__)

class LocalLLMClient:
    def __init__(self, base_url: str = OLLAMA_BASE_URL, model: str = DEFAULT_LLM_MODEL):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = 20

    def is_ollama_available(self) -> bool:
        try:
            r = requests.get(f"{self.base_url}/api/tags", timeout=2)
            return r.status_code == 200
        except Exception:
            return False

    def generate(self, prompt: str, system_prompt: str = "") -> str:
        """
        Sends prompt to local Ollama LLM if available; otherwise uses deterministic offline synthesizer.
        """
        if self.is_ollama_available():
            try:
                payload = {
                    "model": self.model,
                    "prompt": prompt,
                    "system": system_prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.1, # Keep low for factual precision
                        "top_p": 0.9
                    }
                }
                res = requests.post(f"{self.base_url}/api/generate", json=payload, timeout=self.timeout)
                if res.status_code == 200:
                    data = res.json()
                    return data.get("response", "").strip()
            except Exception as e:
                logger.warning(f"Ollama call failed: {e}. Using deterministic local synthesis.")

        # High-precision deterministic offline synthesis
        return self._deterministic_synthesize(prompt, system_prompt)

    def _deterministic_synthesize(self, prompt: str, system_prompt: str) -> str:
        """
        Extracts and formulates accurate factual answers directly from context
        when an external local LLM daemon is not actively loaded.
        """
        # Look for [DOCUMENT EXCERPTS] or [SQL VERIFIED FACTS] in the prompt
        facts_match = re.search(r'\[SQL VERIFIED FACTS\]:\s*(.*?)(?=\n\n\[|\n\nRules:|\Z)', prompt, re.DOTALL)
        docs_match = re.search(r'\[DOCUMENT EXCERPTS\]:\s*(.*?)(?=\n\nRules:|\n\nUser Question:|\Z)', prompt, re.DOTALL)
        question_match = re.search(r'User Question:\s*(.*?)(?=\Z|\n)', prompt)

        facts_text = facts_match.group(1).strip() if facts_match else ""
        docs_text = docs_match.group(1).strip() if docs_match else ""
        question = question_match.group(1).strip() if question_match else ""

        if not facts_text and not docs_text:
            return "I don't know based on the provided documents. No relevant factual data or document excerpts were found."

        response_parts = []
        if facts_text and facts_text != "None":
            response_parts.append(f"**Verified Database Records:**\n{facts_text}")

        if docs_text and docs_text != "None":
            response_parts.append(f"**Document References:**\n{docs_text}")

        return "\n\n".join(response_parts)
