from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()

def _bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    return default if value is None else value.strip().lower() in {"1", "true", "yes", "on"}

@dataclass
class Settings:
    api_key: str = os.getenv("API_KEY", "change-this-development-key")
    llm_provider: str = os.getenv("LLM_PROVIDER", "offline").lower()
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    reranker_model: str = os.getenv("RERANKER_MODEL", "cross-encoder/ms-marco-MiniLM-L-6-v2")
    use_bm25: bool = _bool("USE_BM25", True)
    use_reranker: bool = _bool("USE_RERANKER", False)
    use_query_rewriting: bool = _bool("USE_QUERY_REWRITING", False)
    top_k: int = int(os.getenv("TOP_K", "5"))
    candidate_k: int = int(os.getenv("CANDIDATE_K", "50"))
    chunk_size: int = int(os.getenv("CHUNK_SIZE", "900"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "120"))
    confidence_threshold: float = float(os.getenv("CONFIDENCE_THRESHOLD", "0.10"))

    def validate(self):
        if self.top_k < 1 or self.candidate_k < self.top_k:
            raise ValueError("Require candidate_k >= top_k >= 1")
        if self.chunk_size < 100 or not 0 <= self.chunk_overlap < self.chunk_size:
            raise ValueError("Invalid chunk size/overlap")
        if self.llm_provider not in {"offline", "openai"}:
            raise ValueError("LLM_PROVIDER must be 'offline' or 'openai'")

settings = Settings()
