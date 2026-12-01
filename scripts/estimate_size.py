import pathlib
from pypdf import PdfReader

total = 0
for p in pathlib.Path("data/raw").rglob("*"):
    if p.suffix == ".pdf":
        total += sum(len(pg.extract_text() or "") for pg in PdfReader(p).pages)
    elif p.suffix == ".txt":
        total += len(p.read_text(errors="ignore"))
tokens = total / 4
chunks = tokens / 550
print(f"chars={total:,}  est_chunks={chunks:,.0f}  "
      f"MB@1536d={chunks*9.5/1024:.1f}  MB@512d={chunks*5.5/1024:.1f}")