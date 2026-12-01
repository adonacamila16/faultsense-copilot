import time
from openai import AzureOpenAI, RateLimitError, APIConnectionError
from app.config import settings as s

DIM = 512
client = AzureOpenAI(azure_endpoint=s.aoai_endpoint, api_key=s.aoai_key,
                     api_version=s.aoai_api_version)

def embed_texts(texts, batch=64):
    out = []
    for i in range(0, len(texts), batch):
        b = texts[i:i + batch]
        for attempt in range(6):
            try:
                r = client.embeddings.create(model=s.embed_deployment, input=b, dimensions=DIM)
                out.extend(d.embedding for d in r.data)
                break
            except (RateLimitError, APIConnectionError):
                time.sleep(2 ** attempt * 2)
        else:
            raise RuntimeError(f"embedding failed at batch {i}")
        print(f"embedded {len(out)}/{len(texts)}", flush=True)
    return out