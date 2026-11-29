import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.core.database import SessionLocal
from src.retrieval.vector_store import FaissVectorStore
from src.orchestrator.orchestrator import DocumentAssistantOrchestrator

def test_questions():
    db = SessionLocal()
    vector_store = FaissVectorStore()
    assistant = DocumentAssistantOrchestrator(db, vector_store)

    test_queries = [
        "What is the total contract value?",
        "What are the eligibility criteria mentioned in the tender?",
        "What is the total planned quantity of piling in the BOQ?",
        "What is the project's scheduled completion date?",
        "What does the contract say about Liquidated Damages (LD)?",
        "What is the vendor's material delivery deadline?",
        "What is the lunch menu in the site cafeteria?" # Should trigger "I don't know"
    ]

    print("=========================================================")
    print("TESTING OFFLINE DOCUMENT ASSISTANT GROUNDED RETRIEVAL")
    print("=========================================================\n")

    for idx, q in enumerate(test_queries, 1):
        print(f"[{idx}] Question: {q}")
        res = assistant.query(q)
        print(f"    Intent: {res['intent']}")
        print(f"    Citations Count: {len(res['citations'])}")
        for c in res['citations'][:2]:
            loc = f"Page {c['page']}" if c.get('page') else f"Sheet {c.get('sheet')}"
            print(f"    -> Source: {c['document']} ({loc}) | Score: {c['score']}")
        print(f"    Answer Preview: {res['answer'][:250]}...\n")
        print("-" * 60)

    db.close()

if __name__ == "__main__":
    test_questions()
