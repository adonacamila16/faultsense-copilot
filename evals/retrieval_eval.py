import json, sys, statistics, pathlib
from app.retrieval import retrieve

gold = json.load(open("evals/golden_v0.json", encoding="utf-8"))
modes = sys.argv[1:] or ["hybrid", "hybrid_semantic"]
K, res = 5, {}

for mode in modes:
    ranks, lat = [], []
    for g in gold:
        hits, t = retrieve(g["question"], mode, K)
        lat.append(t["search_ms"])
        ids = [h["id"] for h in hits]
        ranks.append(ids.index(g["chunk_id"]) + 1 if g["chunk_id"] in ids else None)
    n = len(gold)
    res[mode] = {"n": n,
                 "hit@1": round(sum(r == 1 for r in ranks) / n, 3),
                 "hit@5": round(sum(r is not None for r in ranks) / n, 3),
                 "mrr": round(sum(1 / r for r in ranks if r) / n, 3),
                 "p50_search_ms": statistics.median(lat)}
    print(mode, res[mode], flush=True)

pathlib.Path("evals/results").mkdir(parents=True, exist_ok=True)
json.dump(res, open("evals/results/phase2.json", "w"), indent=2)