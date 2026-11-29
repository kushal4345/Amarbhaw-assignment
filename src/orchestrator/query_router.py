import re

class QueryRouter:
    @staticmethod
    def classify_intent(query: str) -> str:
        """
        Classifies user query into:
        - 'SQL' (exact quantitative/tabular metrics)
        - 'RAG' (clauses, legal conditions, warranties, emails, descriptions)
        - 'HYBRID' (both quantitative calculation and legal/clauses)
        """
        q = query.lower()

        # Keywords for quantitative / SQL metrics
        sql_keywords = [
            "total contract value", "planned quantity", "boq quantity", "how many",
            "quantity of", "remaining quantity", "unit rate", "cost of", "completion date",
            "start date", "progress of", "capacity of"
        ]

        # Keywords for textual / contractual / RAG clauses
        rag_keywords = [
            "clause", "liquidated damages", "penalty", "eligibility", "criteria",
            "warranty", "guarantee", "material delivery deadline", "dispatch",
            "terms and conditions", "grace period", "scope of work", "specification"
        ]

        has_sql = any(k in q for k in sql_keywords)
        has_rag = any(k in q for k in rag_keywords)

        if has_sql and has_rag:
            return "HYBRID"
        elif has_sql:
            return "SQL"
        elif has_rag:
            return "RAG"
        
        # Default to hybrid/RAG if ambiguous
        return "RAG"
