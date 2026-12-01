import json, pathlib, random
from openai import AzureOpenAI
from app.config import settings as s

c = AzureOpenAI(azure_endpoint=s.aoai_endpoint, api_key=s.aoai_key, api_version=s.aoai_api_version)
out = pathlib.Path("data/raw/synthetic"); out.mkdir(parents=True, exist_ok=True)

EQUIP = ["ABB ACS580 drive", "Siemens S7-1200 PLC", "Atlas Copco GA55 compressor",
         "Grundfos CR pump", "Fanuc M-20iD robot", "conveyor line 3 gearbox"]
KINDS = ["maintenance work order", "shift handover note", "near-miss incident report"]

PROMPT = """Write a realistic {kind} for a manufacturing plant.
Equipment: {eq}. Plant: Plant-{plant}. Include: ticket id, date, technician full name,
employee id, phone number, symptoms, fault code if relevant, actions taken, root cause,
parts replaced, and any lockout/tagout steps. 200-350 words. Plain text only."""

for i in range(30):
    kind, eq = random.choice(KINDS), random.choice(EQUIP)
    r = c.chat.completions.create(model=s.chat_deployment, temperature=0.9, max_tokens=600,
        messages=[{"role": "user", "content": PROMPT.format(kind=kind, eq=eq, plant=random.randint(1, 4))}])
    (out / f"{i:02d}_{kind.replace(' ', '_')}.txt").write_text(r.choices[0].message.content)
print("done")