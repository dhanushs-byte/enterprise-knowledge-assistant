from pathlib import Path
from knowledge_assistant.ingestion import ingest

BASE = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    ingest(BASE / "data/raw", BASE / "data/processed/file_cache.json", BASE / "indexes/chunks.json")
