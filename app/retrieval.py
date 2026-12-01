import time
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from azure.search.documents.models import VectorizedQuery
from openai import AzureOpenAI
from app.config import settings as s

aoai = AzureOpenAI(azure_endpoint=s.aoai_endpoint, api_key=s.aoai_key,
                   api_version=s.aoai_api_version)
sc = SearchClient(s.search_endpoint, s.search_index, AzureKeyCredential(s.search_key))
FIELDS = ["id", "content", "source", "page", "vendor", "equipment_type", "doc_type"]

def embed_query(q: str):
    return aoai.embeddings.create(model=s.embed_deployment, input=q, dimensions=512).data[0].embedding

def _filter(**kv):
    parts = [f"{k} eq '{v.replace(chr(39), chr(39)*2)}'" for k, v in kv.items() if v]
    return " and ".join(parts) or None

def retrieve(query, mode="hybrid", k=5, vendor=None, doc_type=None):
    """mode: keyword | vector | hybrid | hybrid_semantic. Returns (hits, timings_ms)."""
    kw = dict(select=FIELDS, top=k, filter=_filter(vendor=vendor, doc_type=doc_type))
    t0 = time.perf_counter()
    if mode in ("vector", "hybrid", "hybrid_semantic"):
        vec = embed_query(query)
        kw["vector_queries"] = [VectorizedQuery(vector=vec, k_nearest_neighbors=50, fields="vector")]
    t1 = time.perf_counter()
    if mode in ("keyword", "hybrid", "hybrid_semantic"):
        kw["search_text"] = query
    if mode == "hybrid_semantic":
        kw["query_type"] = "semantic"
        kw["semantic_configuration_name"] = "sem-config"
    hits = [{**{f: r[f] for f in FIELDS}, "score": r["@search.score"],
             "reranker_score": r.get("@search.reranker_score")} for r in sc.search(**kw)]
    t2 = time.perf_counter()
    return hits, {"embed_ms": round((t1 - t0) * 1000), "search_ms": round((t2 - t1) * 1000)}