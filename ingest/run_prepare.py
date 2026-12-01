import json, pathlib, re, sys
from collections import Counter
from ingest.extract import extract, metadata
from ingest.chunk import chunk_doc

records = []
for p in sorted(pathlib.Path("data/raw").rglob("*")):
    if p.suffix not in (".pdf", ".txt"):
        continue
    meta = metadata(p)
    chunks = chunk_doc(extract(p))
    slug = re.sub(r"[^A-Za-z0-9_-]", "_", p.stem)[:60]
    for i, (page, text) in enumerate(chunks):
        records.append({"id": f"{slug}-{i}", "content": text, "source": p.name,
                        "page": page, **meta})
    print(f"{len(chunks):4} chunks  {meta['vendor']:14} {meta['equipment_type']:13} {p.name}")

print("\ntotal chunks:", len(records))
print(Counter(r["doc_type"] for r in records))

if "--no-embed" not in sys.argv:
    from ingest.embed import embed_texts
    vecs = embed_texts([r["content"] for r in records])
    for r, v in zip(records, vecs):
        r["vector"] = [round(x, 6) for x in v]

pathlib.Path("data").mkdir(exist_ok=True)
with open("data/chunks.jsonl", "w", encoding="utf-8") as f:
    for r in records:
        f.write(json.dumps(r) + "\n")
print("saved data/chunks.jsonl")