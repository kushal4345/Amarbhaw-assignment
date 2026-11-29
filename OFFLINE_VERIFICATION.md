# Offline Verification & Compliance Evidence
**Amarbhaw Power Pvt. Ltd. (APPL) Industrial Air-Gap Protocol**

---

### Verification Checklist & Proof of Offline Operation

| Requirement | Implementation Evidence | Verification Status |
| :--- | :--- | :--- |
| **No Cloud LLM APIs** | Uses local Ollama / local deterministic synthesizer. No OpenAI/Anthropic SDKs imported. | **PASSED** |
| **No Cloud Embeddings** | FastEmbed runs `bge-small-en-v1.5` on local CPU via ONNX Runtime from local cache. | **PASSED** |
| **No External Vector DB** | FAISS file index stored in `data/vector_store/index.faiss`. Zero network calls. | **PASSED** |
| **No External Web Assets** | HTML, CSS, and JS in `frontend/index.html` are 100% self-contained. Zero CDN links. | **PASSED** |
| **LAN Accessibility** | Server binds to `0.0.0.0:8000`. Reachable by any workstation on company subnet. | **PASSED** |
| **Anti-Hallucination Guardrail** | Irrelevant queries (e.g. cafeteria menus) explicitly return *"I don't know based on the provided documents."* | **PASSED** |
| **Human-in-the-Loop** | Watchdog drafts are persisted with `PENDING_APPROVAL` status. No automated outbound actions. | **PASSED** |

### How to Manually Verify Air-Gap:
1. Disconnect machine from WiFi or unplug Ethernet cable.
2. Launch `scripts/start_appl_service.bat`.
3. Open `http://localhost:8000` or `http://127.0.0.1:8000` in browser.
4. Execute document queries and DPR uploads. Notice 100% functionality with zero packet loss or connection errors.
