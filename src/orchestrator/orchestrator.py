import re
import logging
from sqlalchemy.orm import Session
from src.core.models import Project, Contract, BoqItem, ScheduleMilestone, DprActualItem, AuditLog
from src.retrieval.vector_store import FaissVectorStore
from src.computation.schedule_math import ScheduleMathEngine
from src.orchestrator.query_router import QueryRouter
from src.orchestrator.llm_client import LocalLLMClient

logger = logging.getLogger(__name__)

class DocumentAssistantOrchestrator:
    def __init__(self, db: Session, vector_store: FaissVectorStore = None, llm_client: LocalLLMClient = None):
        self.db = db
        self.vector_store = vector_store or FaissVectorStore()
        self.llm = llm_client or LocalLLMClient()
        self.math_engine = ScheduleMathEngine()

    def query(self, user_question: str, project_id: str = "PRJ-APPL-JODHPUR-50MW") -> dict:
        """
        Coordinates SQL, FAISS RAG, deterministic calculation, and local LLM synthesis.
        """
        intent = QueryRouter.classify_intent(user_question)
        sql_facts = []
        citations = []
        retrieved_chunks = []

        # 1. Fetch Structured SQL Facts if needed
        if intent in ["SQL", "HYBRID"]:
            sql_facts = self._fetch_sql_facts(user_question, project_id)

        # 2. Retrieve Semantic Chunks via FAISS if needed
        if intent in ["RAG", "HYBRID"] or not sql_facts:
            retrieved_chunks = self.vector_store.search(user_question, top_k=4, project_id=project_id)
            # High-confidence threshold to prevent answering unrelated queries
            high_conf_chunks = [c for c in retrieved_chunks if c.get("score", 0) >= 0.62]
            
            # Check if any question keywords appear in chunks
            q_tokens = [w for w in re.findall(r'\w+', user_question.lower()) if len(w) > 3 and w not in ["what", "does", "about", "which", "there", "where", "when", "tell"]]
            grounded_chunks = []
            for c in high_conf_chunks:
                c_text = c.get("chunk_text", "").lower()
                if any(tok in c_text for tok in q_tokens):
                    grounded_chunks.append(c)

            retrieved_chunks = grounded_chunks

            for c in retrieved_chunks:
                citation_info = {
                    "document": c.get("filename"),
                    "page": c.get("page_number"),
                    "sheet": c.get("sheet_name"),
                    "cell": c.get("cell_range"),
                    "section": c.get("section"),
                    "score": round(c.get("score", 0), 4),
                    "excerpt": c.get("chunk_text")
                }
                citations.append(citation_info)

        # 3. Check if anything was found
        if not sql_facts and not retrieved_chunks:
            return {
                "answer": "I don't know based on the provided documents. The requested information was not found in the indexed project records or documents.",
                "intent": intent,
                "citations": [],
                "sql_facts": []
            }

        # 4. Construct Grounded Prompt
        prompt = self._build_prompt(user_question, sql_facts, citations)
        system_prompt = (
            "You are the Amarbhaw Power Pvt. Ltd. (APPL) Offline AI Document Assistant.\n"
            "Rules:\n"
            "1. Answer strictly using ONLY the provided verified facts and document excerpts.\n"
            "2. Never fabricate, extrapolate, or assume information.\n"
            "3. If the answer is not in the text, state clearly: 'I don't know based on the provided documents.'\n"
            "4. Always mention the source document name and page number or sheet name."
        )

        raw_answer = self.llm.generate(prompt=prompt, system_prompt=system_prompt)

        # 5. Log Query Audit
        audit = AuditLog(
            event_type="CHAT_QUERY",
            details=f"Question: '{user_question}' | Intent: {intent} | Citations: {len(citations)}",
            status="SUCCESS"
        )
        self.db.add(audit)
        self.db.commit()

        return {
            "answer": raw_answer,
            "intent": intent,
            "citations": citations,
            "sql_facts": sql_facts
        }

    def _fetch_sql_facts(self, question: str, project_id: str) -> list[str]:
        q_lower = question.lower()
        facts = []

        project = self.db.query(Project).filter_by(id=project_id).first()
        if not project:
            return facts

        # Project value & dates
        if any(k in q_lower for k in ["contract value", "worth", "cost of project", "total value"]):
            facts.append(
                f"Project: '{project.name}' - Total Agreed Contract Value: INR {project.total_contract_value:,.2f} "
                f"(Client: {project.client_name})"
            )

        if any(k in q_lower for k in ["completion date", "scheduled date", "finish date", "cod"]):
            facts.append(
                f"Project Scheduled Planned Completion Date: {project.planned_completion_date} "
                f"(Start Date: {project.start_date})"
            )

        # BOQ Items
        boq_items = self.db.query(BoqItem).filter_by(project_id=project_id).all()
        for item in boq_items:
            # Check if item description or code is mentioned
            words = item.description.lower().split() + [item.item_code.lower()]
            match = any(w in q_lower for w in ["piling", "cement", "mms", "module", "inverter", "cable", "substation"] if w in item.description.lower())
            
            if match or "boq" in q_lower or "all items" in q_lower or "quantity" in q_lower:
                # Find any actual progress recorded
                actual = self.db.query(DprActualItem).filter_by(boq_item_id=item.id).order_by(DprActualItem.id.desc()).first()
                completed = actual.cumulative_quantity if actual else 0.0
                remaining = max(0.0, item.planned_quantity - completed)

                facts.append(
                    f"BOQ Item [{item.item_code}]: {item.description} | Unit: {item.unit} | "
                    f"Planned Qty: {item.planned_quantity:,.2f} | Completed: {completed:,.2f} | "
                    f"Remaining Balance: {remaining:,.2f} {item.unit} | Rate: INR {item.unit_rate:,.2f} | "
                    f"Total Item Value: INR {item.total_amount:,.2f}"
                )

        return facts

    def _build_prompt(self, question: str, sql_facts: list[str], citations: list[dict]) -> str:
        prompt = f"User Question: {question}\n\n"

        if sql_facts:
            prompt += "[SQL VERIFIED FACTS]:\n"
            for f in sql_facts:
                prompt += f"- {f}\n"
            prompt += "\n"

        if citations:
            prompt += "[DOCUMENT EXCERPTS]:\n"
            for idx, c in enumerate(citations, 1):
                loc = f"Page {c['page']}" if c.get('page') else f"Sheet {c.get('sheet')}"
                prompt += f"Source [{idx}] ({c['document']}, {loc}):\n\"{c['excerpt']}\"\n\n"

        prompt += (
            "Rules:\n"
            "1. Answer using ONLY the verified facts and excerpts above.\n"
            "2. If the answer is not mentioned, respond: 'I don't know based on the provided documents.'\n"
            "3. Cite the exact document and page/sheet for every statement.\n"
            "4. Do not invent any numbers or clauses."
        )

        return prompt
