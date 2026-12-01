import json, random, pathlib
from openai import AzureOpenAI
from app.config import settings as s

random.seed(7)
c = AzureOpenAI(azure_endpoint=s.aoai_endpoint, api_key=s.aoai_key, api_version=s.aoai_api_version)
docs = [json.loads(l) for l in open("data/chunks.jsonl", encoding="utf-8")]
docs = [d for d in docs if len(d["content"]) > 600]

QUOTA = {"manual": 20, "regulation": 8, "incident_report": 8, "internal_record": 4}
PROMPT = """You write test questions for a plant maintenance and safety assistant.
Read the passage and write ONE question a technician or safety officer might realistically ask,
answerable from this passage. Rules:
- Do not copy distinctive phrases verbatim; paraphrase like a real person would.
- The question must stand alone: name the equipment, vendor or standard if the passage does. Never say "the passage".
Return JSON: {{"question": "...", "answer_notes": "key facts that answer it, one sentence"}}

Passage:
{p}"""

out = []
for dt, n in QUOTA.items():
    pool = [d for d in docs if d["doc_type"] == dt]
    for d in random.sample(pool, min(n, len(pool))):
        r = c.chat.completions.create(
            model=s.judge_deployment, max_completion_tokens=1000,
            response_format={"type": "json_object"},
            messages=[{"role": "user", "content": PROMPT.format(p=d["content"][:2500])}])
        j = json.loads(r.choices[0].message.content)
        out.append({"question": j["question"], "answer_notes": j["answer_notes"],
                    "chunk_id": d["id"], "source": d["source"], "page": d["page"], "doc_type": dt})
        print(len(out), j["question"], flush=True)

json.dump(out, open("evals/golden_v0.json", "w", encoding="utf-8"), indent=2)
print("saved", len(out))