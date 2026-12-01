from .config import settings

FALLBACK = "I could not find a sufficiently relevant source in the indexed documents to answer this question."

def build_context(chunks):
    return "\n\n".join(
        f"[{c['file']}, p.{c['page'] if c.get('page') is not None else 'n/a'}] {c['text']}"
        for c in chunks
    )

def generate_answer(question, chunks):
    if not chunks:
        return FALLBACK
    context = build_context(chunks)
    if settings.llm_provider == "openai":
        if not settings.openai_api_key:
            raise RuntimeError("OpenAI provider selected but OPENAI_API_KEY is missing.")
        from openai import OpenAI
        client = OpenAI(api_key=settings.openai_api_key)
        response = client.chat.completions.create(
            model=settings.openai_model,
            temperature=0,
            messages=[
                {"role": "system", "content": (
                    "Answer only from the supplied company context. Do not use outside knowledge. "
                    "If unsupported, say you cannot find the answer. Include a citation in the exact "
                    "format [filename, p.N] for every factual claim."
                )},
                {"role": "user", "content": f"Question: {question}\n\nContext:\n{context}"}
            ],
        )
        return response.choices[0].message.content or FALLBACK

    # Offline extractive mode: returns retrieved evidence with explicit source labels.
    best = chunks[:3]
    return "Based on the indexed documents:\n" + "\n".join(
        f"- {c['text']} [{c['file']}, p.{c['page'] if c.get('page') is not None else 'n/a'}]"
        for c in best
    )

def validate_citations(answer, chunks):
    import re
    if answer.strip() == FALLBACK:
        return True
    citations = re.findall(r"\[([^\]]+),\s*p\.([^\]]+)\]", answer)
    if not citations:
        return False
    valid = {(c["file"], str(c.get("page") if c.get("page") is not None else "n/a")) for c in chunks}
    return any((name.strip(), page.strip()) in valid for name, page in citations)
