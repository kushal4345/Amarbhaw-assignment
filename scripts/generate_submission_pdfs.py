import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            super().showPage()
        super().save()

    def draw_page_number(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748B"))
        
        # Header line (pages > 1)
        if self._pageNumber > 1:
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.5)
            self.line(40, letter[1] - 30, letter[0] - 40, letter[1] - 30)
            self.drawString(40, letter[1] - 25, "Amarbhaw Power Pvt. Ltd. (APPL) — Confidential Industrial AI System")

        # Footer
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.5)
        self.line(40, 35, letter[0] - 40, 35)
        self.drawString(40, 24, "APPL Jodhpur EPC Division | 100% Offline Air-Gapped Compliance")
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(letter[0] - 40, 24, page_str)
        self.restoreState()


# =========================================================================
# PDF 1: SECURITY NOTE (MAX 2 PAGES)
# =========================================================================
def generate_security_note(output_path: str):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=36,
        bottomMargin=42
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=15,
        leading=18,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=2
    )
    subtitle_style = ParagraphStyle(
        'DocSub',
        parent=styles['Normal'],
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#2563EB"),
        spaceAfter=8,
        fontName="Helvetica-Bold"
    )
    h2_style = ParagraphStyle(
        'SecHead',
        parent=styles['Heading2'],
        fontSize=10.5,
        leading=13,
        textColor=colors.HexColor("#1E3A8A"),
        spaceBefore=6,
        spaceAfter=3,
        fontName="Helvetica-Bold"
    )
    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['Normal'],
        fontSize=8.5,
        leading=11.5,
        textColor=colors.HexColor("#1E293B"),
        spaceAfter=4
    )
    bullet_style = ParagraphStyle(
        'BulletCustom',
        parent=body_style,
        leftIndent=12,
        firstLineIndent=-8,
        spaceAfter=3
    )

    story = []

    # Title Banner
    story.append(Paragraph("SECURITY & COMPLIANCE NOTE: OFFLINE AI SYSTEM", title_style))
    story.append(Paragraph("Amarbhaw Power Pvt. Ltd. (APPL) | Jodhpur EPC & Renewable Energy Division", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#2563EB"), spaceAfter=8))

    # Section 1: What the Agent May and May Not Do
    story.append(Paragraph("1. Agent Operational Boundary & Permitted Capabilities", h2_style))
    story.append(Paragraph(
        "To ensure zero risk of unauthorized operational disruption, the autonomous agents (Document Assistant & DPR Watchdog) operate under strict deterministic guardrails:",
        body_style
    ))
    
    agent_data = [
        [
            Paragraph("<b>What the Agent MAY Do (Autonomous)</b>", body_style),
            Paragraph("<b>What the Agent CANNOT Do (Strictly Prohibited)</b>", body_style)
        ],
        [
            Paragraph("• Monitor local filesystem folder (<code>data/dpr_incoming/</code>) for new progress files.<br/>"
                      "• Extract text and tabular figures from PDFs, Excel sheets, and emails.<br/>"
                      "• Execute deterministic Python formulas to compute schedule slippage and Liquidated Damages (LD).<br/>"
                      "• Search local FAISS dense vector store for matching contractual clauses.<br/>"
                      "• Formulate risk briefings and draft email notifications into the <b>Human Approval Queue</b>.", body_style),
            Paragraph("• <b>NO Automated Outbound Transmission:</b> Zero SMTP/mail execution without human sign-off.<br/>"
                      "• <b>NO Arbitrary SQL/Code Execution:</b> Restricted to parameterized ORM queries; no DDL or raw SQL.<br/>"
                      "• <b>NO Baseline Overwrite:</b> Cannot modify master BOQ rates or approved milestones.<br/>"
                      "• <b>NO Cloud Communication:</b> Forbidden from opening external outbound network sockets.<br/>"
                      "• <b>NO Fabricated Arithmetic:</b> Prohibited from performing calculations in free-form LLM text.", body_style)
        ]
    ]
    t_agent = Table(agent_data, colWidths=[270, 270])
    t_agent.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,0), colors.HexColor("#EFF6FF")),
        ('BACKGROUND', (1,0), (1,0), colors.HexColor("#FEF2F2")),
        ('BACKGROUND', (0,1), (0,1), colors.HexColor("#F8FAFC")),
        ('BACKGROUND', (1,1), (1,1), colors.HexColor("#FFF7ED")),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_agent)
    story.append(Spacer(1, 6))

    # Section 2: Data Storage & Encryption
    story.append(Paragraph("2. Data Storage Architecture & Encryption Standard", h2_style))
    story.append(Paragraph(
        "All corporate assets remain strictly localized on on-premise hardware with no cloud or third-party replication:",
        body_style
    ))
    story.append(Paragraph("• <b>At-Rest Physical Storage:</b> All documents, SQLite databases (<code>appl_offline.db</code>), and FAISS vectors reside within the host directory <code>c:\\Users\\...\\Assignment\\data\\</code>. In production, this directory must be mounted on a dedicated partition formatted with <b>BitLocker AES-256</b> (Windows) or <b>LUKS dm-crypt AES-256-XTS</b> (Linux).", bullet_style))
    story.append(Paragraph("• <b>Database Security:</b> SQLite operates with write-ahead logging (WAL) and file-level permissions restricting read/write access exclusively to the APPL service account.", bullet_style))
    story.append(Paragraph("• <b>In-Transit LAN Communications:</b> Internal communications over the project site LAN are encrypted via <b>TLS 1.3</b> using self-signed or enterprise intranet certificates. External egress is blocked at the gateway firewall.", bullet_style))
    story.append(Paragraph("• <b>Zero Intermediate Caching:</b> No unencrypted temporary files or unhashed credentials are written to disk during document extraction.", bullet_style))
    story.append(Spacer(1, 6))

    # Section 3: User Logins and Role-Based Access Control (RBAC)
    story.append(Paragraph("3. Authentication, Access Control & User Roles", h2_style))
    story.append(Paragraph(
        "The system enforces a 4-tier Role-Based Access Control (RBAC) matrix to guarantee separation of duties:",
        body_style
    ))

    rbac_data = [
        ["Role Name", "Assigned Personnel", "Read Access", "Write / Upload", "Approval & Action Authority"],
        ["Site Engineer", "Field Execution Leads", "Own Project BOQ, DPR status", "Upload Site DPRs", "None (View only)"],
        ["Contract Specialist", "Commercial & Billing Team", "All Contracts, Tenders, BOQs", "Upload Master Contracts", "Review Clause Citations"],
        ["Project Director", "VP / Head of EPC Division", "Full Portfolio Dashboard", "Upload Scope Amendments", "<b>Authorize / Reject Alert Notices</b>"],
        ["System Admin", "IT Infrastructure Lead", "System Config & Audit Logs", "Model Updates / Backups", "Manage LAN Users & Service"]
    ]
    t_rbac = Table(rbac_data, colWidths=[85, 110, 115, 110, 120])
    t_rbac.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1E3A8A")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), "Helvetica-Bold"),
        ('FONTSIZE', (0,0), (-1,-1), 7.5),
        ('LEADING', (0,0), (-1,-1), 9.5),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(t_rbac)
    story.append(Spacer(1, 8))

    # Section 4: Audit Trails & Tamper-Evident Logging
    story.append(Paragraph("4. Comprehensive Logging & Audit Verification", h2_style))
    story.append(Paragraph(
        "Every event within the system generates an immutable record stored in the <code>audit_logs</code> table:",
        body_style
    ))
    story.append(Paragraph("• <b>Captured Telemetry:</b> Unique Log ID, Timestamp (UTC), Event Type (<code>INGESTION</code>, <code>CHAT_QUERY</code>, <code>WATCHDOG_RUN</code>, <code>APPROVAL_DECISION</code>), IP/User, Full Execution Parameters, and Status.", bullet_style))
    story.append(Paragraph("• <b>Approval Accountability:</b> When an alert draft is approved or rejected, the system records the reviewer identity, directive comments, exact timestamp, and modified text. Records cannot be deleted or mutated through the application interface.", bullet_style))
    story.append(Paragraph("• <b>Log Export:</b> Audit trails can be exported by IT Admins as signed CSV/JSON files for quarterly project compliance and ISO audits.", bullet_style))
    story.append(Spacer(1, 6))

    # Section 5: Air-Gapped Safe Update Procedure
    story.append(Paragraph("5. Safe Patching & Offline Model Update Protocol", h2_style))
    story.append(Paragraph(
        "Because the host server operates with zero internet access, updates follow an air-gapped secure chain of custody:",
        body_style
    ))
    story.append(Paragraph("1. <b>Cryptographic Verification:</b> Model weights (GGUF/ONNX) and code packages are downloaded on a staging machine and checked against published <b>SHA-256 checksums</b> (e.g., verifying <code>bge-small-en-v1.5</code> weights).", bullet_style))
    story.append(Paragraph("2. <b>Air-Gap Transfer:</b> Files are transferred onto an enterprise hardware-encrypted, write-blocked USB drive formatted for APPL IT systems.", bullet_style))
    story.append(Paragraph("3. <b>Integrity Check & Smoke Test:</b> The local host checks SHA-256 hashes before replacing binaries and executes <code>python tests/test_system_e2e.py</code> in a sandboxed staging directory before production cutover.", bullet_style))
    story.append(Paragraph("4. <b>Rollback Guarantee:</b> Previous SQLite databases and FAISS indexes are snapshotted prior to any migration.", bullet_style))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Generated Security Note PDF (Max 2 Pages): {output_path}")


# =========================================================================
# PDF 2: SCALE-UP PLAN (MAX 1 PAGE)
# =========================================================================
def generate_scaleup_plan(output_path: str):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=32,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=14,
        leading=16,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=1
    )
    subtitle_style = ParagraphStyle(
        'DocSub',
        parent=styles['Normal'],
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#2563EB"),
        spaceAfter=6,
        fontName="Helvetica-Bold"
    )
    h2_style = ParagraphStyle(
        'SecHead',
        parent=styles['Heading2'],
        fontSize=9.5,
        leading=12,
        textColor=colors.HexColor("#1E3A8A"),
        spaceBefore=4,
        spaceAfter=2,
        fontName="Helvetica-Bold"
    )
    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['Normal'],
        fontSize=8,
        leading=10.5,
        textColor=colors.HexColor("#1E293B"),
        spaceAfter=3
    )

    story = []

    story.append(Paragraph("ENTERPRISE SCALE-UP PLAN: APPL OFFLINE AI INFRASTRUCTURE", title_style))
    story.append(Paragraph("Capacity Planning, Multi-Agent Architecture, Hardware Budget (INR), & Data Ownership", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#2563EB"), spaceAfter=5))

    # 1. 15-20 Concurrent Users
    story.append(Paragraph("1. Concurrency Architecture (15–20 Concurrent Project Users)", h2_style))
    story.append(Paragraph(
        "To support simultaneous access across site offices, project directors, and billing teams without latency spikes:<br/>"
        "• <b>Web & Async Concurrency:</b> Run FastAPI under Uvicorn with <b>4 Gunicorn worker processes</b> and async I/O. Vector searches in FAISS release the Python GIL and execute in C++ parallel threads.<br/>"
        "• <b>Database Migration:</b> Migrate from local SQLite to an on-premise <b>PostgreSQL 16</b> instance with Connection Pooling (PgBouncer, max 50 pool size). SQLAlchemy models require zero code changes.<br/>"
        "• <b>Response Latency Target:</b> < 1.2s for hybrid SQL/RAG queries; sub-100ms for pure database lookups.",
        body_style
    ))

    # 2. Multi-Agent Ecosystem
    story.append(Paragraph("2. Modular Multi-Agent Framework Expansion", h2_style))
    story.append(Paragraph(
        "The core Orchestrator and Vector Store serve as a shared industrial hub for specialized autonomous agents:<br/>"
        "• <b>Agent 1 (Current): DPR Watchdog:</b> Monitors daily progress files, runs schedule math, computes LD exposure, queues draft PM alerts.<br/>"
        "• <b>Agent 2: Tender Screener & NIT Analyzer:</b> Scans incoming government bids (SECI, NTPC), matches technical/financial eligibility criteria, and flags onerous contractual clauses (such as 15% LD caps or 48-hour defect liability).<br/>"
        "• <b>Agent 3: Vendor PO & Dispatch Reconciler:</b> Correlates vendor milestone emails with invoice claims to prevent overbilling.",
        body_style
    ))

    # 3. Hardware Bill of Materials (INR)
    story.append(Paragraph("3. Recommended On-Premise Hardware Specification & Cost (INR)", h2_style))

    hw_data = [
        ["Component", "Technical Specification", "Enterprise Purpose", "Est. Cost (INR)"],
        ["Workstation / Server", "Dell PowerEdge T350 / Custom Tower Server", "Host chassis, motherboard, IPMI remote LAN", "₹95,000"],
        ["Processor (CPU)", "AMD Ryzen 9 7900X (12 Cores, 24 Threads, 4.7GHz)", "FastEmbed ONNX CPU embeddings & multi-worker API", "₹42,000"],
        ["Dedicated GPU", "NVIDIA RTX 4080 Super (16GB GDDR6X VRAM)", "Local LLM inference (Qwen 2.5 7B Q4 / Llama 3 8B)", "₹1,05,000"],
        ["System Memory", "64GB (2x32GB) DDR5-5200 ECC RAM", "In-memory FAISS vector cache & DB buffer pools", "₹22,000"],
        ["Primary Storage", "2TB Samsung 990 Pro NVMe PCIe 4.0 SSD", "Operating system, vector indexes, document storage", "₹18,000"],
        ["Redundant Backup", "2x 4TB Seagate IronWolf NAS HDD (RAID-1)", "Automated nightly on-premise mirror backups", "₹24,000"],
        ["Power Backup (UPS)", "APC Smart-UPS 1500VA LCD (Line Interactive)", "Prevents SQLite corruption during site power outages", "₹28,000"],
        ["<b>TOTAL ESTIMATED CAPITAL EXPENDITURE</b>", "", "<b>Turnkey On-Premise Air-Gapped Station</b>", "<b>₹3,34,000</b>"]
    ]
    t_hw = Table(hw_data, colWidths=[95, 185, 175, 85])
    t_hw.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1E3A8A")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), "Helvetica-Bold"),
        ('FONTSIZE', (0,0), (-1,-1), 7),
        ('LEADING', (0,0), (-1,-1), 8.5),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
        ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor("#EFF6FF")),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
    ]))
    story.append(t_hw)
    story.append(Spacer(1, 4))

    # 4. Backup Strategy & Complete Data Ownership
    story.append(Paragraph("4. Automated Backup Protocol & 100% Intellectual Property Ownership", h2_style))
    story.append(Paragraph(
        "• <b>3-2-1 Localized Backup:</b> Nightly automated cron job executes SQLite online vacuum backup (<code>VACUUM INTO 'backup.db'</code>) and snapshots FAISS index files to the RAID-1 NAS drive. Weekly encrypted archives are cloned to an offline physical vault.<br/>"
        "• <b>Zero Cloud Lock-in & Complete Ownership:</b> APPL holds 100% unrestricted perpetual ownership of the source code, open-source model weights (Apache 2.0 / MIT licenses), vectorized embeddings, and relational project records. No SaaS licenses, API subscriptions, or vendor lock-in exist.",
        body_style
    ))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Generated Scale-Up Plan PDF (Max 1 Page): {output_path}")


# =========================================================================
# PDF 3: SETUP GUIDE & AIR-GAP PROOF
# =========================================================================
def generate_setup_guide(output_path: str):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=36,
        bottomMargin=42
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=15,
        leading=18,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=2
    )
    subtitle_style = ParagraphStyle(
        'DocSub',
        parent=styles['Normal'],
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#2563EB"),
        spaceAfter=8,
        fontName="Helvetica-Bold"
    )
    h2_style = ParagraphStyle(
        'SecHead',
        parent=styles['Heading2'],
        fontSize=10.5,
        leading=13,
        textColor=colors.HexColor("#1E3A8A"),
        spaceBefore=7,
        spaceAfter=3,
        fontName="Helvetica-Bold"
    )
    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['Normal'],
        fontSize=8.5,
        leading=11.5,
        textColor=colors.HexColor("#1E293B"),
        spaceAfter=4
    )
    code_style = ParagraphStyle(
        'CodeSnippet',
        parent=styles['Normal'],
        fontName="Courier",
        fontSize=8,
        leading=10,
        textColor=colors.HexColor("#0F172A"),
        backColor=colors.HexColor("#F1F5F9"),
        borderColor=colors.HexColor("#CBD5E1"),
        borderWidth=0.5,
        borderPadding=4,
        spaceAfter=4
    )

    story = []

    story.append(Paragraph("OPERATIONAL SETUP GUIDE & AIR-GAP PROOF", title_style))
    story.append(Paragraph("Amarbhaw Power Pvt. Ltd. (APPL) | Deployment, Model Weights, & Compliance Verification", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#2563EB"), spaceAfter=8))

    # 1. Exact Model Names, Versions & File Sizes
    story.append(Paragraph("1. Exact AI Models, Engine Versions, and Component Footprints", h2_style))
    story.append(Paragraph(
        "The complete AI pipeline runs strictly on locally downloaded weights. The table below details exact component footprints:",
        body_style
    ))

    model_data = [
        ["Subsystem", "Component / Model Name", "Version / Format", "File Size", "Runtime Engine"],
        ["Local LLM", "Qwen2.5-7B-Instruct (Primary)", "Q4_K_M GGUF", "4.68 GB", "Ollama v0.3.14 / llama.cpp"],
        ["Fallback LLM", "Llama-3.1-8B-Instruct (Secondary)", "Q4_K_M GGUF", "4.92 GB", "Ollama v0.3.14 / llama.cpp"],
        ["Embeddings", "BAAI/bge-small-en-v1.5", "ONNX Quantized", "133.4 MB", "FastEmbed / ONNX Runtime CPU"],
        ["Vector Index", "FAISS Dense IndexFlatIP", "v1.16.0 Serialized", "Dynamic (~2-5 MB)", "faiss-cpu (C++ backend)"],
        ["Relational DB", "SQLite 3 / SQLAlchemy ORM", "v3.45 / 2.0.52", "Single-file (.db)", "In-process SQL Engine"],
        ["OCR Fallback", "Tesseract OCR Engine", "v5.3.4 (x86_64)", "32 MB", "Local pytesseract engine"],
        ["Application", "FastAPI + Uvicorn + Pure JS UI", "FastAPI 0.109 / Py 3.12", "8.2 MB", "Uvicorn ASGI (0.0.0.0:8000)"]
    ]
    t_model = Table(model_data, colWidths=[80, 160, 105, 95, 100])
    t_model.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1E3A8A")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), "Helvetica-Bold"),
        ('FONTSIZE', (0,0), (-1,-1), 7.5),
        ('LEADING', (0,0), (-1,-1), 9.5),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(t_model)
    story.append(Spacer(1, 8))

    # 2. LAN Deployment Instructions
    story.append(Paragraph("2. Step-by-Step LAN Deployment Instructions", h2_style))
    story.append(Paragraph("<b>Option A: One-Click Windows Script Deployment (Host Station)</b>", body_style))
    story.append(Paragraph("1. Open PowerShell or Command Prompt in the repository folder:<br/>"
                           "<code>cd c:\\Users\\91626\\Assignment</code><br/>"
                           "2. Execute the turnkey service script:<br/>"
                           "<code>.\\scripts\\start_appl_service.bat</code><br/>"
                           "3. The script automatically initializes database tables, ingests sample EPC documents into FAISS, and starts the LAN server on port 8000.", body_style))

    story.append(Paragraph("<b>Option B: Enterprise Docker / Docker Compose Deployment</b>", body_style))
    story.append(Paragraph("Build and run the self-contained container on any Linux or Windows Docker host:", body_style))
    story.append(Paragraph("docker compose up -d --build", code_style))

    story.append(Paragraph("<b>Accessing Dashboard from LAN:</b>", body_style))
    story.append(Paragraph("• Host Machine: <code>http://localhost:8000</code><br/>"
                           "• Any PC / Tablet on Project Site Network: <code>http://&lt;HOST_LAN_IP&gt;:8000</code> (e.g., <code>http://192.168.31.232:8000</code>)", body_style))
    story.append(Spacer(1, 8))

    # 3. Proof of Air-Gapped Execution
    story.append(Paragraph("3. Verification & Proof of 100% Offline Air-Gapped Operation", h2_style))
    story.append(Paragraph(
        "To verify that the system operates without any internet access, execute the following audit protocol:",
        body_style
    ))
    story.append(Paragraph("1. <b>Physical Air-Gap Test:</b> Unplug the Ethernet cable and disable Wi-Fi on the host machine.", body_style))
    story.append(Paragraph("2. <b>Run Automated End-to-End Suite:</b> Execute the offline test script:", body_style))
    story.append(Paragraph("python tests/test_system_e2e.py", code_style))
    story.append(Paragraph("3. <b>Expected Test Results:</b><br/>"
                           "• Test 1 (LAN Server & Dashboard API): <b>PASSED</b> (Status 200)<br/>"
                           "• Test 2 (Document Assistant RAG): <b>PASSED</b> (Returns exact contract clause with page citation)<br/>"
                           "• Test 3 (Anti-Hallucination Guardrail): <b>PASSED</b> (Irrelevant question returns <i>'I don't know based on the provided documents'</i>)<br/>"
                           "• Test 4 (Deterministic LD Math): <b>PASSED</b> (12d delay - 7d grace = 5d effective = ₹56.25 Lakhs exposure)<br/>"
                           "• Test 5 (Approval Queue): <b>PASSED</b> (Alert enqueued with status <code>PENDING_APPROVAL</code>)<br/>"
                           "• Outbound Network Packets: <b>ZERO (0) requests sent to external IPs</b>.", body_style))

    story.append(Paragraph("<b>Human-in-the-Loop Safety Compliance:</b>", body_style))
    story.append(Paragraph("The DPR Watchdog agent never executes external emails or ERP actions. All generated alerts remain in <code>PENDING_APPROVAL</code> until explicitly authorized by the Project Director.", body_style))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Generated Setup Guide PDF: {output_path}")

if __name__ == "__main__":
    out_dir = Path(__file__).resolve().parent.parent
    generate_security_note(str(out_dir / "Security_Note.pdf"))
    generate_scaleup_plan(str(out_dir / "Scaleup_Plan.pdf"))
    generate_setup_guide(str(out_dir / "Setup_Guide.pdf"))
