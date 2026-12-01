import json, pathlib
from app.retrieval import retrieve

QS = [
 ("What are the steps to lock out and tag out a machine before servicing?", ["1910.147", "osha3120", "hazardous energy"]),
 ("Who must perform periodic inspection of energy control procedures?", ["1910.147", "osha3120"]),
 ("What are the general requirements for machine guarding?", ["1910.212", "niosh"]),
 ("How should hot work be controlled to prevent fires and explosions?", ["hot_work"]),
 ("What caused the combustible dust explosion at the milling facility?", ["didion"]),
 ("What led to the wheel plant aluminum dust incident?", ["hayes"]),
 ("What happened during the gas blow at the power plant?", ["kleen"]),
 ("Compressor shuts down on high discharge temperature, what should I check?", ["atlas"]),
 ("Pump vibration and noise during operation, possible causes?", ["grundfos"]),
 ("Robot alarm servo error, how do I troubleshoot?", ["fanuc"]),
 ("Drive overcurrent fault, how to trace the cause?", ["acs580", "g120"]),
 ("PLC diagnostics: how to read module error status?", ["s7", "1200"]),
 ("Safety relay will not reset after emergency stop", ["pilz", "pnoz", "sirius", "3sk"]),
 ("Hydraulic system pressure is low, what to check?", ["parker", "rexroth", "hydraulic"]),
]

def hit_rank(hits, subs):
    for i, h in enumerate(hits, 1):
        if any(x in h["source"].lower() for x in subs):
            return i
    return None

out, K = {}, 5
for mode in ("keyword", "vector", "hybrid"):
    ranks = []
    for q, subs in QS:
        hits, _ = retrieve(q, mode, K)
        ranks.append(hit_rank(hits, subs))
    hit = sum(r is not None for r in ranks) / len(QS)
    mrr = sum(1 / r for r in ranks if r) / len(QS)
    out[mode] = {"hit@5": round(hit, 2), "mrr": round(mrr, 2), "ranks": ranks}
    print(f"{mode:8} hit@{K}={hit:.2f}  mrr={mrr:.2f}  ranks={ranks}")

pathlib.Path("evals/results").mkdir(parents=True, exist_ok=True)
json.dump(out, open("evals/results/baseline.json", "w"), indent=2)