from pathlib import Path
import csv, hashlib, json, time
from pypdf import PdfReader
from docx import Document
from .config import settings

SUPPORTED = {".pdf", ".docx", ".csv"}

def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()

def extract_file(path: Path) -> list[dict]:
    ext = path.suffix.lower()
    records = []
    if ext == ".pdf":
        reader = PdfReader(str(path))
        for page_no, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            if text.strip():
                records.append({"text": text, "page": page_no})
    elif ext == ".docx":
        doc = Document(str(path))
        text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
        for table in doc.tables:
            for row in table.rows:
                text += "\n" + " | ".join(cell.text.strip() for cell in row.cells)
        if text.strip():
            records.append({"text": text, "page": None})
    elif ext == ".csv":
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            for row_no, row in enumerate(csv.DictReader(f), start=2):
                text = "; ".join(f"{k}: {v}" for k, v in row.items() if v not in (None, ""))
                if text.strip():
                    records.append({"text": text, "page": row_no})
    return records

def chunk_text(text: str, size: int | None = None, overlap: int | None = None) -> list[str]:
    size = size or settings.chunk_size
    overlap = settings.chunk_overlap if overlap is None else overlap
    if size <= 0 or overlap < 0 or overlap >= size:
        raise ValueError("Require size > overlap >= 0")
    text = " ".join(text.split())
    if not text:
        return []
    chunks, start = [], 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            boundary = text.rfind(" ", start, end)
            if boundary > start + size // 2:
                end = boundary
        chunks.append(text[start:end].strip())
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks

def ingest(raw_dir: Path, cache_path: Path, index_path: Path):
    started = time.perf_counter()
    raw_dir.mkdir(parents=True, exist_ok=True)
    cache = json.loads(cache_path.read_text("utf-8")) if cache_path.exists() else {}
    new_cache, skipped, reindexed, chunks = {}, 0, 0, []
    skipped_files = []
    for path in sorted(raw_dir.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in SUPPORTED:
            continue
        rel = str(path.relative_to(raw_dir)).replace("\\", "/")
        file_hash = sha256_file(path)
        if rel in cache and cache[rel].get("hash") == file_hash:
            file_chunks = cache[rel]["chunks"]
            skipped += 1
        else:
            reindexed += 1
            try:
                extracted = extract_file(path)
                file_chunks = []
                for record in extracted:
                    for idx, piece in enumerate(chunk_text(record["text"])):
                        stable = hashlib.sha256(f"{rel}|{record['page']}|{idx}|{piece}".encode()).hexdigest()[:20]
                        file_chunks.append({
                            "chunk_id": stable, "file": rel, "page": record["page"],
                            "snippet": piece[:240], "text": piece, "hash": file_hash
                        })
            except Exception as exc:
                skipped_files.append({"file": rel, "reason": str(exc)})
                continue
        new_cache[rel] = {"hash": file_hash, "chunks": file_chunks}
        chunks.extend(file_chunks)
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(new_cache, ensure_ascii=False, indent=2), "utf-8")
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(json.dumps(chunks, ensure_ascii=False), "utf-8")
    elapsed = round(time.perf_counter() - started, 3)
    summary = {"files": len(new_cache), "chunks": len(chunks), "seconds": elapsed,
               "unchanged": skipped, "reindexed": reindexed, "skipped_files": skipped_files}
    print(json.dumps(summary, indent=2))
    return summary

if __name__ == "__main__":
    base = Path(__file__).resolve().parents[2]
    ingest(base / "data/raw", base / "data/processed/file_cache.json", base / "indexes/chunks.json")
