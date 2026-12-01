from pathlib import Path
import json, re
from collections import defaultdict
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from rank_bm25 import BM25Okapi
from .config import settings

def reciprocal_rank_fusion(*ranked_lists, k=60):
    scores = defaultdict(float)
    for ranked in ranked_lists:
        for rank, item in enumerate(ranked, start=1):
            key = item["chunk_id"] if isinstance(item, dict) else item
            scores[key] += 1.0 / (k + rank)
    return sorted(scores, key=scores.get, reverse=True)

def tokenize(text):
    return re.findall(r"\b\w+\b", text.lower())

class Retriever:
    def __init__(self, index_path="indexes/chunks.json", config=None):
        self.config = config or settings
        path = Path(index_path)
        self.chunks = json.loads(path.read_text("utf-8")) if path.exists() else []
        self.by_id = {c["chunk_id"]: c for c in self.chunks}
        self.vectorizer = None
        self.matrix = None
        self.bm25 = None
        self.encoder = None
        if self.chunks:
            self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
            self.matrix = self.vectorizer.fit_transform([c["text"] for c in self.chunks])
            self.bm25 = BM25Okapi([tokenize(c["text"]) for c in self.chunks])

    def _vector_rank(self, query, limit):
        if not self.chunks:
            return []
        q = self.vectorizer.transform([query])
        sims = cosine_similarity(q, self.matrix)[0]
        ids = np.argsort(sims)[::-1][:limit]
        return [self.chunks[i]["chunk_id"] for i in ids if sims[i] > 0]

    def _bm25_rank(self, query, limit):
        if not self.bm25:
            return []
        scores = self.bm25.get_scores(tokenize(query))
        ids = np.argsort(scores)[::-1][:limit]
        return [self.chunks[i]["chunk_id"] for i in ids if scores[i] > 0]

    def _rerank(self, query, candidates):
        try:
            from sentence_transformers import CrossEncoder
            if self.encoder is None:
                self.encoder = CrossEncoder(self.config.reranker_model)
            pairs = [(query, self.by_id[cid]["text"]) for cid in candidates]
            scores = self.encoder.predict(pairs)
            return [cid for _, cid in sorted(zip(scores, candidates), reverse=True)]
        except Exception:
            # Optional model unavailable: retain the RRF ordering rather than failing the API.
            return candidates

    def search(self, query, top_k=None):
        top_k = top_k or self.config.top_k
        candidate_k = max(top_k, self.config.candidate_k)
        vector = self._vector_rank(query, candidate_k)
        bm25 = self._bm25_rank(query, candidate_k) if self.config.use_bm25 else []
        ranked = reciprocal_rank_fusion(vector, bm25) if bm25 else vector
        if self.config.use_reranker and ranked:
            ranked = self._rerank(query, ranked[:candidate_k])
        return [self.by_id[cid] for cid in ranked[:top_k]]
