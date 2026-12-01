import re, pathlib, fitz

FOLDER_TYPE = {"manuals": "manual", "regulations": "regulation",
               "incidents": "incident_report", "synthetic": "internal_record"}
VENDORS = {"abb": "ABB", "siemens": "Siemens", "sinamics": "Siemens", "s7": "Siemens",
           "atlas": "Atlas Copco", "grundfos": "Grundfos", "fanuc": "Fanuc",
           "parker": "Parker", "rexroth": "Bosch Rexroth", "pilz": "Pilz",
           "sew": "SEW-Eurodrive", "mitsubishi": "Mitsubishi",
           "osha": "OSHA", "csb": "CSB", "niosh": "NIOSH"}
EQUIP = {"acs": "drive", "g120": "drive", "s120": "drive", "drive": "drive", "sinamics": "drive",
         "plc": "plc", "s7": "plc", "compressor": "compressor", "atlas": "compressor",
         "pump": "pump", "grundfos": "pump", "fanuc": "robot", "robot": "robot",
         "hydraulic": "hydraulic", "parker": "hydraulic", "rexroth": "hydraulic",
         "pilz": "safety_relay", "pnoz": "safety_relay", "sirius": "safety_relay",
         "servo": "servo", "sew": "gearbox", "gear": "gearbox"}

def _lookup(name, table):
    for t in re.split(r"[^a-z0-9]+", name.lower()):
        for k, v in table.items():
            if t.startswith(k):
                return v
    return None

OVERRIDES = {
    "didion_milling_report_for_public_release": {"vendor": "CSB", "equipment_type": "general"},
    "final_holmstrom_statement_kleen_2_24_10": {"vendor": "CSB", "equipment_type": "general"},
    "hayes_report": {"vendor": "CSB", "equipment_type": "general"},
}

def metadata(path: pathlib.Path):
    folder = path.parent.name
    doc_type = FOLDER_TYPE.get(folder, "other")
    if folder == "synthetic":
        return {"vendor": "internal", "equipment_type": "mixed", "doc_type": doc_type}
    m = {"vendor": _lookup(path.stem, VENDORS) or "unknown",
         "equipment_type": _lookup(path.stem, EQUIP) or "general",
         "doc_type": doc_type}
    m.update(OVERRIDES.get(path.stem.lower(), {}))
    return m

def _clean(text):
    out = []
    for l in text.splitlines():
        l = re.sub(r"[ \t]+", " ", l).strip()
        if l and not re.fullmatch(r"(page )?\d{1,4}( of \d+)?", l, re.I):
            out.append(l)
    return out

def _boilerplate(lines, raw):
    if len(raw) < 150:
        return True
    toc = sum(1 for l in lines if re.search(r"\.{4,}\s*\d+$", l))
    return toc / max(len(lines), 1) > 0.3

def extract(path: pathlib.Path):
    """Yield (page_number, lines) for useful pages."""
    if path.suffix == ".txt":
        yield 1, _clean(path.read_text(errors="ignore"))
    elif path.suffix == ".pdf":
        with fitz.open(path) as d:
            for i, pg in enumerate(d, 1):
                raw = pg.get_text()
                lines = _clean(raw)
                if not _boilerplate(lines, raw):
                    yield i, lines