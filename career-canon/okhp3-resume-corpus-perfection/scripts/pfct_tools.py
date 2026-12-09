#!/usr/bin/env python3
"""Helpers for building -PFCT (perfected) copies of role-specific résumés.

The original .docx is never modified. Every edit happens on a copy that keeps the
original's styles, fonts, spacing and section layout, then is saved as
<original-stem>-PFCT.docx in the same folder.

Configure with RESUME_GATE_LEDGER, RESUME_GATE_ROOT and RESUME_GATE_EVIDENCE, then:

    import sys; sys.path.insert(0, "<gate>/scripts")
    import pfct_tools as T
    doc, src = T.open_copy("<path to original .docx>")
    T.outline(doc)                       # numbered list of every paragraph (body, tables)
    T.standard_fixes(doc)                # ledger-driven fixes and TODOs; prints each change
    P = T.paragraphs(doc)
    T.set_text(P[12], "New bullet text")  # rewrite one paragraph, keeping its formatting
    T.insert_after(P[12], "Another bullet in the same style")
    T.delete(P[30])
    out = T.save_pfct(doc, src, record={"company": ..., "job_title": ..., "application_date": ...})
    T.check(out, jd="<job description file or None>", role="<target title>")
    T.pages(out)                          # real page count via LibreOffice
"""
import copy, os, pathlib, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
# Point these at the candidate's private ledger and career root, or pass ledger_path/career_root.
LEDGER = os.environ.get("RESUME_GATE_LEDGER", os.path.join(GATE, "references", "fact-ledger.json"))
CAREER_ROOT = os.environ.get("RESUME_GATE_ROOT", os.path.dirname(os.path.dirname(GATE)))
sys.path.insert(0, HERE)
import grade_resumes as G  # noqa: E402
json = G.json
import docx  # noqa: E402

def open_copy(src):
    if re.search(r"-PFCT\.docx$", src, re.I):
        raise SystemExit("Refusing: source is already a -PFCT file")
    return docx.Document(src), src

def _iter_block_paragraphs(doc):
    for p in doc.paragraphs:
        yield p
    for t in doc.tables:
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    yield p

def paragraphs(doc):
    seen, out = set(), []
    for p in _iter_block_paragraphs(doc):
        if id(p._p) in seen:
            continue
        seen.add(id(p._p)); out.append(p)
    return out

def outline(doc, width=160):
    for i, p in enumerate(paragraphs(doc)):
        if p.text.strip():
            print(f"[{i}] ({p.style.name}) {p.text[:width]}")

def set_text(p, text):
    """Replace a paragraph's text. Keeps paragraph style and the first run's character formatting.
    If the paragraph starts with a bold lead-in run that ends with ':' or '.', and the new text starts
    with the same lead-in, the lead-in keeps its own run."""
    runs = p.runs
    if not runs:
        p.add_run(text); return
    lead = runs[0].text
    if len(runs) > 1 and runs[0].bold and lead.strip() and text.startswith(lead):
        runs[1].text = text[len(lead):]
        for r in runs[2:]:
            r._r.getparent().remove(r._r)
        return
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)

def replace_in(p, old, new):
    """Replace a substring, trying run-by-run first so mixed formatting survives."""
    hit = False
    for r in p.runs:
        if old in r.text:
            r.text = r.text.replace(old, new); hit = True
    if not hit and old in p.text:
        set_text(p, p.text.replace(old, new)); hit = True
    return hit

def insert_after(p, text, like=None):
    """Insert a new paragraph after p, cloned from `like` (default p) so bullets/styles match."""
    src = like if like is not None else p
    new = copy.deepcopy(src._p)
    p._p.addnext(new)
    np_ = docx.text.paragraph.Paragraph(new, p._parent)
    set_text(np_, text)
    return np_

def delete(p):
    p._p.getparent().remove(p._p)

def all_text(doc):
    return "\n".join(p.text for p in paragraphs(doc))

def standard_fixes(doc, allowed_disclosures=(), ledger_path=None):
    """Apply the ledger's mechanical `replacements` and report `todo_patterns`, banned patterns,
    weak openers and restricted disclosures as TODOs for a human-quality rewrite. Prints every change."""
    ledger = json.load(open(ledger_path or LEDGER, encoding="utf8"))
    full = all_text(doc)
    changes, todos = [], []
    for i, p in enumerate(paragraphs(doc)):
        t = p.text
        if not t.strip():
            continue
        for rep in ledger.get("replacements", []):
            if rep.get("context") and not re.search(rep["context"], t):
                continue
            if rep.get("unless_anywhere") and re.search(rep["unless_anywhere"], full):
                continue
            if re.search(rep["pattern"], t):
                new = re.sub(rep["pattern"], rep["replacement"], t)
                if re.sub(rep["pattern"], rep["replacement"], new) != new:
                    todos.append((i, f"LEDGER: replacement {rep.get('id', rep.get('name'))} is not idempotent; narrow its pattern", t))
                    continue
                if new != t:
                    set_text(p, new); changes.append((i, rep["name"], t, new)); t = new
        for g in ledger.get("hard_gates", []):
            if g.get("pattern") and re.search(g["pattern"], t):
                todos.append((i, f"{g['id']} {g['name']}: rewrite so the passage reads naturally without it", t))
        for d in ledger.get("restricted_disclosures", []):
            if d["id"] in allowed_disclosures:
                continue
            if any(re.search(r"\b" + re.escape(term) + r"\b", t, re.I) for term in d.get("terms", [])):
                todos.append((i, f"RESTRICTED ({d['id']}): remove; not allowed for this target", t))
        for tp in ledger.get("todo_patterns", []):
            if re.search(tp["pattern"], t):
                todos.append((i, tp["name"], t))
        if re.search(r"(?im)^\s*(responsible for|helped|assisted with|worked on)\b", t):
            todos.append((i, "WEAK OPENER: start with a strong past-tense verb", t))
    for c in changes:
        print(f"FIXED [{c[0]}] {c[1]}:\n   - {c[2][:200]}\n   + {c[3][:200]}")
    for t in todos:
        print(f"TODO  [{t[0]}] {t[1]}:\n   {t[2][:220]}")
    return changes, todos

def pfct_path(src):
    stem, ext = os.path.splitext(src)
    return f"{stem}-PFCT{ext}"

def save_pfct(doc, src, record=None, prepared=None):
    """Save the -PFCT sibling and stamp it as a hindsight version of the original.

    record: the stamp record for this posting (company, job_title, requisition_id,
    application_date, change_note). Fields missing from it are inherited from the
    original's own stamp when it has one. See references/stamp.md."""
    out = pfct_path(src)
    doc.save(out)
    if record is not None:
        import resume_stamp as STAMP
        rec = {**record, "status": "hindsight"}
        rec.setdefault("change_note", "Hindsight perfected copy of the original")
        STAMP.stamp(out, rec, parent=src, prepared=prepared)
    print("saved", out)
    return out

def check(path, jd=None, role="", allowed_disclosures=(), threshold=85, ledger_path=None, career_root=None):
    ledger = json.load(open(ledger_path or LEDGER, encoding="utf8"))
    allowed = G.load_allowed_numbers(career_root or CAREER_ROOT, ledger)
    text = G.any_text(path)
    jd_text = G.any_text(jd) if jd else None
    r = G.grade(text, G.docx_pages(path), ledger, allowed, jd_text, role,
                allowed=G.allowed_disclosures(role, ledger, allowed_disclosures),
                target_ids=G.target_ids(os.path.dirname(path), path, jd))
    r["pass"] = r["grade"] != "Blocked" and r["total"] >= threshold
    keep = {k: r[k] for k in ("grade", "total", "pass", "fact", "evidence", "tailoring", "voice", "structure",
                               "gates", "findings", "metrics_found", "tailor_note", "jd_missing", "unverified_numbers", "words")}
    print(json.dumps(keep, indent=1, ensure_ascii=False))
    return r

def pages(path):
    """Render with LibreOffice into a scratch folder outside OneDrive and count PDF pages."""
    source = os.path.abspath(path)  # absolute, so a file name can never be read as an option
    if not (os.path.isfile(source) and source.lower().endswith(".docx")):
        raise ValueError("pages: expected an existing .docx file")
    tmp = tempfile.mkdtemp(prefix="pfct-")
    try:
        # Private LibreOffice profile in the scratch folder so parallel runs don't collide.
        profile_arg = "-env:UserInstallation=" + pathlib.Path(tmp, "lo-profile").as_uri()
        argv = ["soffice", profile_arg, "--headless", "--convert-to", "pdf", "--outdir", tmp, source]
        for _ in range(3):
            subprocess.run(argv, capture_output=True, timeout=150, shell=False)
            if any(f.endswith(".pdf") for f in os.listdir(tmp)):
                break
        pdfs = [f for f in os.listdir(tmp) if f.endswith(".pdf")]
        if not pdfs:
            print("pages: render failed"); return None
        out = subprocess.run(["pdfinfo", os.path.join(tmp, pdfs[0])], capture_output=True, text=True).stdout
        m = re.search(r"Pages:\s+(\d+)", out)
        n = int(m.group(1)) if m else None
        print("pages:", n); return n
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

def evidence_lookup(term, limit=5, roots=None):
    """Search the candidate's evidence folders for a claim before keeping or adding it.
    Default roots come from RESUME_GATE_EVIDENCE (os.pathsep-separated) or the career root."""
    if roots is None:
        env = os.environ.get("RESUME_GATE_EVIDENCE")
        roots = env.split(os.pathsep) if env else [CAREER_ROOT]
    hits = []
    for root in roots:
        for dp, _, files in os.walk(root):
            for f in files:
                if f.lower().endswith((".md", ".txt", ".json")) and "retrieval.jsonl" not in f:
                    p = os.path.join(dp, f)
                    try:
                        s = open(p, encoding="utf8", errors="ignore").read()
                    except Exception:
                        continue
                    for m in re.finditer(re.escape(term), s, re.I):
                        hits.append((os.path.relpath(p, CAREER_ROOT), s[max(0, m.start()-120): m.end()+120].replace("\n", " ")))
                        break
            if len(hits) >= limit:
                break
    for h in hits[:limit]:
        print("EVIDENCE", h[0], "|", h[1])
    return hits[:limit]
