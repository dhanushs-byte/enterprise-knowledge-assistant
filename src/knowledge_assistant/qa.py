from .retrieval import Retriever
from .generation import generate_answer, validate_citations, FALLBACK
from .config import settings

class KnowledgeAssistant:
    def __init__(self, index_path="indexes/chunks.json", generator=None, retriever=None):
        self.retriever = retriever or Retriever(index_path, settings)
        self.generator = generator or generate_answer

    def ask(self, question):
        query = question
        if settings.use_query_rewriting:
            # Lightweight deterministic normalization; no extra LLM dependency.
            query = " ".join(question.strip().split())
        chunks = self.retriever.search(query)
        if not chunks:
            return {"answer": FALLBACK, "sources": [], "confidence": 0.0, "grounded": True}
        answer = self.generator(question, chunks)
        grounded = validate_citations(answer, chunks)
        if not grounded:
            answer = FALLBACK
            chunks = []
        top_score = 0.0
        if chunks:
            # Transparent heuristic confidence: source count and lexical overlap, not a probability.
            q_terms = set(question.lower().split())
            doc_terms = set(" ".join(c["text"] for c in chunks).lower().split())
            top_score = min(1.0, len(q_terms & doc_terms) / max(1, len(q_terms)))
        return {
            "answer": answer,
            "sources": [{"file": c["file"], "page": c.get("page"),
                         "snippet": c["snippet"], "chunk_id": c["chunk_id"]} for c in chunks],
            "confidence": round(top_score, 2),
            "grounded": grounded
        }
