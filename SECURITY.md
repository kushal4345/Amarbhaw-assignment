# Security & Reliability Policy
**Amarbhaw Power Pvt. Ltd. (APPL) - Offline AI Architecture**

---

### 1. Air-Gapped / Offline Security Model
- **Zero External Egress:** The system makes zero outbound calls to cloud LLM APIs, telemetry endpoints, or cloud vector stores.
- **Self-Contained Model Weights:** Embeddings are computed locally via ONNX Runtime using locally cached weights (`bge-small-en-v1.5`).
- **No Third-Party CDNs:** The web dashboard embeds all styling and scripting internally, preventing tracking scripts or cross-site asset injection.

### 2. Guardrails Against Arbitrary Execution
- **Strict Query Routing:** The local LLM is never given direct shell access, file execution permissions, or unconstrained SQL execution privileges.
- **SQL Parameterization:** All database operations are mediated by SQLAlchemy ORM with strictly typed queries, eliminating SQL injection vulnerabilities.
- **Input File Sanitization:** Uploaded files are strictly restricted to `.pdf`, `.xlsx`, `.xls`, `.eml`, `.msg`, and `.txt`. Filenames are normalized and hashed with SHA-256 to prevent directory traversal attacks.

### 3. Human-in-the-Loop Approval Safeguard
- Autonomous agents can draft emails and calculate exposure, but have **zero direct SMTP credentials or external messaging permissions**.
- An email or contractual notice can **only** be triggered following an explicit approval action by an authorized Project Director in the Approval Queue.

### 4. Immutable Audit Trail
- Every document ingestion, chat query, watchdog execution, and human approval decision is recorded with a timestamp and user identifier in the `audit_logs` table.
