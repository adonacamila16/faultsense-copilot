import json
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from app.config import settings as s

cred = AzureKeyCredential(s.search_key)
sc = SearchClient(s.search_endpoint, s.search_index, cred)

docs = [json.loads(l) for l in open("data/chunks.jsonl", encoding="utf-8")]
assert "vector" in docs[0], "chunks.jsonl has no vectors; run run_prepare without --no-embed"

failed = 0
for i in range(0, len(docs), 200):
    res = sc.upload_documents(docs[i:i + 200])
    bad = [r for r in res if not r.succeeded]
    failed += len(bad)
    if bad:
        print("failed:", bad[0].key, bad[0].error_message)
    print(f"uploaded {min(i + 200, len(docs))}/{len(docs)}", flush=True)

st = SearchIndexClient(s.search_endpoint, cred).get_index_statistics(s.search_index)
print(f"\nfailed={failed}  stats={dict(st)}")