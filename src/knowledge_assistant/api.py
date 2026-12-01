from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.responses import HTMLResponse
from .config import settings
from .schemas import AskRequest, AskResponse, HealthResponse
from .qa import KnowledgeAssistant

app = FastAPI(title="Enterprise Knowledge Assistant", version="1.0.0",
              description="Grounded company-document Q&A with citations.")
assistant = KnowledgeAssistant()

def require_api_key(x_api_key: str | None = Header(default=None)):
    if not x_api_key or x_api_key != settings.api_key:
        raise HTTPException(status_code=401, detail="Missing or invalid API key")
    return True

@app.get("/health", response_model=HealthResponse)
def health():
    return {"status": "ok", "indexed_chunks": len(assistant.retriever.chunks)}

@app.post("/ask", response_model=AskResponse, dependencies=[Depends(require_api_key)])
def ask(request: AskRequest):
    try:
        result = assistant.ask(request.question)
        return result
    except TimeoutError:
        raise HTTPException(status_code=504, detail="The answer generation request timed out. Please retry.")
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Answer generation failed: {type(exc).__name__}")

@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <html><head><title>Enterprise Knowledge Assistant</title></head>
    <body style='font-family:Arial;max-width:760px;margin:40px auto'>
    <h2>Enterprise Knowledge Assistant</h2>
    <p>Use the interactive API documentation at <a href='/docs'>/docs</a>.</p>
    <p>POST /ask requires the <code>X-API-Key</code> header.</p>
    </body></html>
    """
