import tiktoken

enc = tiktoken.get_encoding("cl100k_base")
MAX_TOK, OVERLAP, MIN_TOK = 550, 50, 40

def _split_long(line):
    ids = enc.encode(line)
    return [enc.decode(ids[i:i + MAX_TOK]) for i in range(0, len(ids), MAX_TOK)]

def chunk_doc(pages):
    """pages: iterable of (page, lines). Returns list of (page_start, text)."""
    items = []
    for page, lines in pages:
        for l in lines:
            for piece in (_split_long(l) if len(enc.encode(l)) > MAX_TOK else [l]):
                items.append((page, piece, len(enc.encode(piece))))
    chunks, cur, tok = [], [], 0

    def emit():
        text = "\n".join(x[1] for x in cur)
        if tok >= MIN_TOK:
            chunks.append((cur[0][0], text))

    for it in items:
        if cur and tok + it[2] > MAX_TOK:
            emit()
            keep, t = [], 0
            for x in reversed(cur):          # carry overlap lines forward
                if t + x[2] > OVERLAP:
                    break
                keep.insert(0, x); t += x[2]
            cur, tok = keep, t
        cur.append(it); tok += it[2]
    if cur:
        emit()
    return chunks