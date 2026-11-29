# Production Scale-Up Plan
**Amarbhaw Power Pvt. Ltd. (APPL) - Enterprise Roadmap**

---

### Phase 1: Database Migration (SQLite -> PostgreSQL)
- **Current State:** Zero-configuration SQLite database (`appl_offline.db`) ideal for edge deployment on site servers.
- **Migration Path:** The application is built using SQLAlchemy ORM. Migrating to an on-premise PostgreSQL cluster requires changing a single environment variable:
  ```env
  DATABASE_URL=postgresql://appl_admin:secure_password@10.0.1.50:5432/appl_epc_db
  ```
- **Benefits:** Concurrent multi-user write transactions across multiple site offices; automated point-in-time recovery (PITR).

---

### Phase 2: Vector Search Clustering
- **Current State:** File-based FAISS vector index with IndexFlatIP.
- **Scale-Up Target:** On-premise self-hosted **Qdrant** or **Milvus** cluster.
- **Capacity:** Supports scaling from 5,000 document chunks to 5,000,000+ chunks across dozens of ongoing utility-scale solar and wind projects without memory degradation.

---

### Phase 3: High-Throughput Local LLM Inference
- **Current State:** Local Ollama running quantized 7B/8B models with fallback extractive synthesizer.
- **Hardware Target:** Dedicated on-premise inference workstation with 1x NVIDIA RTX 4090 (24GB VRAM) or A5000 running **vLLM** or **llama.cpp server**.
- **Performance:** Sub-second generation latency with batch processing capabilities for simultaneous multi-user queries.

---

### Phase 4: Automated Field Telemetry Integration
- **Direct IoT / SCADA Feed:** Connect SCADA telemetry from inverters and weather stations directly to the DPR Watchdog pipeline via local MQTT broker.
- **Real-Time Anomaly Tracking:** Transition from daily batch processing to real-time hourly progress alerts.
