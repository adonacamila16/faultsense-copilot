import time
import re
from typing import Optional
from fastapi import FastAPI
from pydantic import BaseModel
from app.retrieval import retrieve
from app.generate import generate

app = FastAPI(title="FaultSense Copilot")

class Ask(BaseModel):
    question: str
    mode : str = "hybrid_semantic"
    k: int = 5
    vendor: Optional[str] = None
    doc_type: Optional[str] = None

@app.post("/ask")
def ask(req: Ask):
    t = time.perf_counter()
    hits, rt = retrieve(req.question, req.mode, req.k, req.vendor, req.doc_type)
    if req.mode not in ("keyword", "vector", "hybrid", "hybrid_semantic"):
        req.mode = "hybrid_semantic"
    g = generate(req.question, hits)
    used = sorted({int(n) for n in re.findall(r"\[(\d+)\]", g["answer"])})
    valid = [n for n in used if 1 <= n <= len(hits)]
    return {"answer": g["answer"],
            "citations": [{"ref": n, "source": hits[n-1]["source"], "page": hits[n-1]["page"]} for n in valid],
            "invalid_citations": [n for n in used if n not in valid],
            "retrieved": [{"ref": i, "source": h["source"], "page": h["page"], "score": h["score"]}
                          for i, h in enumerate(hits, 1)],
            "timings_ms": {**rt, "llm_ms": g["llm_ms"], "total_ms": round((time.perf_counter() - t) * 1000)},
            "tokens": {"prompt": g["prompt_tokens"], "completion": g["completion_tokens"]}}