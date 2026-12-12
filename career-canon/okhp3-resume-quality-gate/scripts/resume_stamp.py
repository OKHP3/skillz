#!/usr/bin/env python3
"""Stamp a résumé .docx with a visible prepared date and private tracking metadata.

What a reader sees: one small footer line on every page, "Prepared <Mon D, YYYY>"
and "Page N of M". Nothing else is added to the page.

What only the file carries: organization and tracking values in the document
properties, so a file browser or search index can find and sort résumés by
company, posting, title and version. These are identifiers, never a keyword list
and never instructions to screening software.

    python3 resume_stamp.py stamp   --file draft.docx --record stamp.json [--out out.docx]
                                    [--parent earlier.docx] [--prepared YYYY-MM-DD]
                                    [--footer all|first|none]
    python3 resume_stamp.py inspect --file draft.docx
    python3 resume_stamp.py check   --file draft.docx [--expect-prepared YYYY-MM-DD]
    python3 resume_stamp.py pdf     --file draft.docx [--out draft.pdf]

The record is a small JSON object built at run time from the current application.
None of its fields is required, but stamp refuses to write without a company or
a job title. Keys:

    candidate           display name for the author field
    company             employer as posted
    job_title           title exactly as posted
    requisition_id      the posting's ID
    posting_url         the posting's public URL
    job_description     path to the saved description file (only its name and
                        SHA-256 are stored, never the path)
    jd_retrieved        YYYY-MM-DD the description was saved
    application_date    YYYY-MM-DD the résumé was (or will be) sent
    status              draft, submitted, hindsight, master or archived
    change_note         one line on what this version changed
    tags                up to 3 extra organizing tags, such as a role family

This file carries no candidate data. Keep records and stamped files private.
"""
import argparse, datetime as dt, hashlib, json, os, pathlib, re, shutil, subprocess, sys, tempfile, zipfile
from xml.sax.saxutils import escape

SCHEMA = "resume-stamp/1"
PREFIX = "Resume."
MAX_VALUE = 255
MAX_HISTORY = 20
MAX_EXTRA_TAGS = 3
STATUSES = {"draft", "submitted", "hindsight", "master", "archived"}
FOOTER_STYLE_MARK = "Prepared "
CUSTOM_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/custom-properties"
CUSTOM_CT = "application/vnd.openxmlformats-officedocument.custom-properties+xml"
FMTID = "{D5CDD505-2E9C-101B-9397-08002B2CF9AE}"
# A value that looks like a local path or an account folder is refused, so a stamp
# never records where the candidate keeps files.
PATHLIKE = re.compile(r"(^[A-Za-z]:[\\/])|(^/)|(^~)|([\\/](Users|home|OneDrive[^\\/]*|Library|Documents)[\\/])", re.I)
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _now():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def human_date(d):
    return f"{d.strftime('%b')} {d.day}, {d.year}"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _clean(value, field):
    if value is None:
        return ""
    value = re.sub(r"\s+", " ", str(value)).strip()
    if len(value) > MAX_VALUE:
        raise SystemExit(f"{field} is longer than {MAX_VALUE} characters")
    if field != "posting_url" and PATHLIKE.search(value):
        raise SystemExit(f"{field} looks like a local path; store a name, not a location")
    return value


# ---------- custom properties (docProps/custom.xml) ----------

def _custom_part(path):
    try:
        with zipfile.ZipFile(path) as z:
            if "docProps/custom.xml" not in z.namelist():
                return ""
            return z.read("docProps/custom.xml").decode("utf8")
    except zipfile.BadZipFile:
        return ""


def _other_properties(path):
    """Properties this tool does not own, as their original XML, so their types survive."""
    return [m.group(0) for m in re.finditer(r'<property\b[^>]*\bname="([^"]+)"[^>]*>.*?</property>',
                                            _custom_part(path), re.S)
            if not m.group(1).startswith(PREFIX)]


def read_resume_props(path):
    return {k: v for k, v in read_custom(path).items() if k.startswith(PREFIX)}


def read_custom(path):
    xml = _custom_part(path)
    out = {}
    for name, body in re.findall(r'<property[^>]*name="([^"]+)"[^>]*>(.*?)</property>', xml, re.S):
        m = re.search(r">([^<]*)</vt:", body)
        val = m.group(1) if m else ""
        out[name] = (val.replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"')
                     .replace("&apos;", "'").replace("&amp;", "&"))
    return out


def _custom_xml(props, others=()):
    rows = list(others) + [
        f'<property fmtid="{FMTID}" pid="0" name="{escape(name, {chr(34): "&quot;"})}">'
        f"<vt:lpwstr>{escape(str(value))}</vt:lpwstr></property>" for name, value in sorted(props.items())]
    # Property IDs start at 2 and must be unique; renumber in order.
    rows = [re.sub(r'\bpid="\d+"', f'pid="{pid}"', row, count=1) for pid, row in enumerate(rows, start=2)]
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/custom-properties" '
            'xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">'
            + "".join(rows) + "</Properties>")


def write_custom(path, props):
    """Replace this tool's Resume.* properties; keep every other custom property as written."""
    others = _other_properties(path)
    tmp = path + ".stamp-tmp"
    try:
        _rewrite(path, tmp, props, others)
        os.replace(tmp, path)
    except PermissionError:
        raise SystemExit(f"cannot write {_name(path)}: close it in Word or any other program and run again")
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def _rewrite(path, tmp, props, others):
    with zipfile.ZipFile(path) as src, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as dst:
        names = src.namelist()
        for item in src.infolist():
            data = src.read(item.filename)
            if item.filename == "docProps/custom.xml":
                continue
            if item.filename == "[Content_Types].xml" and b"/docProps/custom.xml" not in data:
                data = data.replace(b"</Types>", (f'<Override PartName="/docProps/custom.xml" '
                                                  f'ContentType="{CUSTOM_CT}"/></Types>').encode())
            if item.filename == "_rels/.rels" and b"docProps/custom.xml" not in data:
                ids = [int(x) for x in re.findall(rb'Id="rId(\d+)"', data)] or [0]
                data = data.replace(b"</Relationships>", (f'<Relationship Id="rId{max(ids) + 1}" Type="{CUSTOM_REL}" '
                                                          f'Target="docProps/custom.xml"/></Relationships>').encode())
            dst.writestr(item, data)
        if "_rels/.rels" not in names:
            raise SystemExit("not a Word package: _rels/.rels is missing")
        dst.writestr("docProps/custom.xml", _custom_xml(props, others))


# ---------- footer ----------

def _field(paragraph, instr, placeholder):
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    def run_with(child):
        r = OxmlElement("w:r"); r.append(child); paragraph._p.append(r); return r
    begin = OxmlElement("w:fldChar"); begin.set(qn("w:fldCharType"), "begin"); run_with(begin)
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = f" {instr} "; run_with(it)
    sep = OxmlElement("w:fldChar"); sep.set(qn("w:fldCharType"), "separate"); run_with(sep)
    paragraph.add_run(placeholder)
    end = OxmlElement("w:fldChar"); end.set(qn("w:fldCharType"), "end"); run_with(end)


def _remove_stamp_lines(footer):
    for p in list(footer.paragraphs):
        if p.text.startswith(FOOTER_STYLE_MARK):
            p._p.getparent().remove(p._p)


def _set_footer(footer, prepared):
    from docx.shared import Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    _remove_stamp_lines(footer)
    fresh = [q for q in footer.paragraphs]
    fresh = fresh if len(fresh) == 1 and not fresh[0].text.strip() and not fresh[0]._p.xpath(
        ".//w:fldChar|.//w:drawing") else []
    p = footer.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for text in (f"{FOOTER_STYLE_MARK}{human_date(prepared)}", "  ·  Page "):
        p.add_run(text)
    _field(p, "PAGE", "1")
    p.add_run(" of ")
    _field(p, "NUMPAGES", "1")
    for r in p.runs:
        r.font.size = Pt(8)
        r.font.color.rgb = RGBColor(0x59, 0x59, 0x59)
    # A fresh footer starts with one empty paragraph that would add a blank line.
    for q in fresh:
        q._p.getparent().remove(q._p)


def _even_pages(doc):
    return bool(doc.settings.odd_and_even_pages_header_footer)


def stamp_footer(doc, prepared, mode):
    if mode == "none":
        return
    even = _even_pages(doc)
    for section in doc.sections:
        if mode == "first":
            section.different_first_page_header_footer = True
            section.first_page_footer.is_linked_to_previous = False
            _set_footer(section.first_page_footer, prepared)
            # Pages after the first keep their own footer content, minus any stamp line.
            later = [section.footer] + ([section.even_page_footer] if even else [])
            for f in later:
                if not f.is_linked_to_previous:
                    _remove_stamp_lines(f)
        else:
            if section.different_first_page_header_footer:
                _set_footer(section.first_page_footer, prepared)
            _set_footer(section.footer, prepared)
            if even:
                _set_footer(section.even_page_footer, prepared)


def _active_footers(doc):
    """(section index, kind, footer) for every footer Word actually shows."""
    even = _even_pages(doc)
    for i, section in enumerate(doc.sections):
        yield i, "default", section.footer
        if section.different_first_page_header_footer:
            yield i, "first", section.first_page_footer
        if even:
            yield i, "even", section.even_page_footer


def _stamp_lines(footer):
    return [p.text for p in footer.paragraphs if p.text.startswith(FOOTER_STYLE_MARK)]


def footer_text(doc):
    return [t for _, _, f in _active_footers(doc) for t in _stamp_lines(f)]


def footer_gaps(doc):
    """Active footers missing the stamp line when the default footer carries it."""
    gaps = []
    stamped_default = {i for i, kind, f in _active_footers(doc) if kind == "default" and _stamp_lines(f)}
    for i, kind, f in _active_footers(doc):
        if kind == "even" and i in stamped_default and not _stamp_lines(f):
            gaps.append(f"section {i + 1} even-page footer has no 'Prepared' line")
    return gaps


# ---------- stamp ----------

def _norm(value):
    return re.sub(r"\s+", " ", str(value or "")).strip().casefold()


def _name(path):
    return re.split(r"[\\/]", str(path))[-1]


INHERITED = {"company": "Company", "job_title": "JobTitle", "requisition_id": "RequisitionId",
             "posting_url": "PostingUrl", "jd_retrieved": "JobDescriptionRetrieved",
             "application_date": "ApplicationDate"}


def build_props(record, file_path, parent, prepared, prior):
    parent_props = read_resume_props(parent) if parent else {}
    earlier = {**prior, **parent_props}
    record = dict(record)
    # Posting details carry forward only for the same opening. A record that names
    # a different company or title starts clean, and a key present in the record
    # (even empty) is never filled from an earlier stamp.
    same_opening = all(
        not record.get(key) or _norm(record.get(key)) == _norm(earlier.get(PREFIX + prop))
        for key, prop in (("company", "Company"), ("job_title", "JobTitle")))
    inherit = earlier if same_opening else {}
    for key, prop in INHERITED.items():
        if key not in record and inherit.get(PREFIX + prop):
            record[key] = inherit[PREFIX + prop]
    company = _clean(record.get("company"), "company")
    title = _clean(record.get("job_title"), "job_title")
    if not (company or title):
        raise SystemExit("record needs a company or a job_title")
    status = _clean(record.get("status") or "draft", "status").lower()
    if status not in STATUSES:
        raise SystemExit(f"status must be one of {sorted(STATUSES)}")
    for key in ("jd_retrieved", "application_date"):
        if record.get(key) and not DATE.match(str(record[key])):
            raise SystemExit(f"{key} must be YYYY-MM-DD")
    extra = [_clean(t, "tags") for t in (record.get("tags") or []) if str(t).strip()]
    if len(extra) > MAX_EXTRA_TAGS:
        raise SystemExit(f"at most {MAX_EXTRA_TAGS} extra tags; metadata is for organizing, not keywords")

    base_versions = [int(v) for v in (prior.get(PREFIX + "Version"), parent_props.get(PREFIX + "Version"))
                     if v and str(v).isdigit()]
    version = max(base_versions) + 1 if base_versions else (2 if parent or prior else 1)
    history = []
    for source in (prior, parent_props):
        try:
            history = json.loads(source.get(PREFIX + "History") or "[]") or history
        except ValueError:
            pass
        if history:
            break
    previous = parent or (file_path if prior else None)
    history.append({"v": version, "prepared": prepared.isoformat(), "status": status,
                    "from": _name(previous) if previous else "",
                    "from_sha256": sha256_file(previous)[:16] if previous and os.path.exists(previous) else "",
                    "note": _clean(record.get("change_note"), "change_note")[:120]})
    history = history[-MAX_HISTORY:]

    jd = record.get("job_description")
    if jd and not os.path.exists(jd):
        raise SystemExit(f"job description file not found: {_name(jd)}")
    keep_jd = "job_description" not in record
    jd_name = _name(jd) if jd else (inherit.get(PREFIX + "JobDescriptionFile", "") if keep_jd else "")
    jd_sha = sha256_file(jd) if jd else (inherit.get(PREFIX + "JobDescriptionSha256", "") if keep_jd else "")
    props = {
        PREFIX + "Stamp": SCHEMA,
        PREFIX + "Company": company,
        PREFIX + "JobTitle": title,
        PREFIX + "RequisitionId": _clean(record.get("requisition_id"), "requisition_id"),
        PREFIX + "PostingUrl": _clean(record.get("posting_url"), "posting_url"),
        PREFIX + "JobDescriptionFile": _clean(jd_name, "job_description"),
        PREFIX + "JobDescriptionSha256": jd_sha,
        PREFIX + "JobDescriptionRetrieved": _clean(record.get("jd_retrieved"), "jd_retrieved"),
        PREFIX + "ApplicationDate": _clean(record.get("application_date"), "application_date"),
        PREFIX + "Prepared": prepared.isoformat(),
        PREFIX + "Status": status,
        PREFIX + "Version": str(version),
        PREFIX + "ParentFile": _name(previous) if previous else "",
        PREFIX + "ParentSha256": sha256_file(previous) if previous and os.path.exists(previous) else "",
        PREFIX + "ChangeNote": _clean(record.get("change_note"), "change_note"),
        PREFIX + "History": json.dumps(history, separators=(",", ":")),
    }
    tags = [t for t in (company, title, _clean(record.get("requisition_id"), "requisition_id"),
                        f"v{version}", status) if t] + extra
    return {k: v for k, v in props.items() if v != ""}, tags, version


def stamp(file_path, record, out=None, parent=None, prepared=None, footer="all"):
    import docx
    out = out or file_path
    prior = read_resume_props(file_path)
    prepared = prepared or dt.date.today()
    props, tags, version = build_props(record, file_path, parent, prepared, prior)
    doc = docx.Document(file_path)
    stamp_footer(doc, prepared, footer)
    cp = doc.core_properties
    candidate = _clean(record.get("candidate"), "candidate")
    company, title = props.get(PREFIX + "Company", ""), props.get(PREFIX + "JobTitle", "")
    target = " at ".join(x for x in (title, company) if x)
    cp.title = (f"{candidate} résumé, {target}" if candidate else f"Résumé, {target}")[:MAX_VALUE]
    cp.subject = target[:MAX_VALUE]
    cp.keywords = "; ".join(tags)[:MAX_VALUE]
    cp.category = "Résumé"
    cp.comments = ""
    cp.content_status = props[PREFIX + "Status"]
    cp.version = str(version)
    cp.author = candidate
    cp.last_modified_by = candidate
    now = _now()
    cp.created = cp.created if prior and cp.created else now
    cp.modified = now
    cp.revision = (cp.revision or 0) + 1
    doc.save(out)
    write_custom(out, props)
    return inspect(out)


# ---------- inspect / check / pdf ----------

def docx_document(path):
    import docx
    return docx.Document(path)


def inspect(path):
    doc = docx_document(path)
    cp = doc.core_properties
    return {
        "file": os.path.basename(path),
        "footer": footer_text(doc),
        "core": {"title": cp.title, "subject": cp.subject, "keywords": cp.keywords, "category": cp.category,
                 "comments": cp.comments,
                 "author": cp.author, "last_modified_by": cp.last_modified_by, "content_status": cp.content_status,
                 "version": cp.version, "revision": cp.revision,
                 "created": cp.created.isoformat() if cp.created else None,
                 "modified": cp.modified.isoformat() if cp.modified else None},
        "custom": read_custom(path),
    }


def check(path, expect_prepared=None):
    info = inspect(path)
    problems = []
    custom, core = info["custom"], info["core"]
    if custom.get(PREFIX + "Stamp") != SCHEMA:
        problems.append("no résumé stamp; run stamp before delivery")
    if not info["footer"]:
        problems.append("no 'Prepared' footer line")
    prepared = custom.get(PREFIX + "Prepared")
    if prepared and info["footer"]:
        want = human_date(dt.date.fromisoformat(prepared))
        if not all(want in f for f in info["footer"]):
            problems.append(f"footer date does not match Prepared {prepared}")
    if expect_prepared and prepared != expect_prepared:
        problems.append(f"Prepared is {prepared}, expected {expect_prepared}")
    problems.extend(footer_gaps(docx_document(path)))
    # Keywords may hold only the recorded identifiers plus a few extra tags,
    # whatever separator a keyword list uses.
    remainder = core.get("keywords") or ""
    known = [custom.get(PREFIX + k, "") for k in ("Company", "JobTitle", "RequisitionId", "Status")]
    known.append("v" + custom.get(PREFIX + "Version", ""))
    for ident in sorted((k for k in known if k and k != "v"), key=len, reverse=True):
        remainder = remainder.replace(ident, " ")
    extras = [t for t in re.split(r"[;,|/\n\t]+", remainder) if t.strip()]
    if len(extras) > MAX_EXTRA_TAGS:
        problems.append("keywords field holds more than organizing tags")
    for k, v in list(custom.items()) + [("core." + k, v) for k, v in core.items() if isinstance(v, str)]:
        if k.endswith("PostingUrl"):
            continue
        if v and PATHLIKE.search(v):
            problems.append(f"{k} records a local path")
    if core.get("comments"):
        problems.append("comments field is not empty")
    return {"pass": not problems, "problems": problems, **info}


def to_pdf(path, out=None):
    """Render with LibreOffice and carry the stamp into the PDF's document information."""
    source = os.path.abspath(path)  # absolute, so a file name can never be read as an option
    if not (os.path.isfile(source) and source.lower().endswith(".docx")):
        raise SystemExit("pdf: expected an existing .docx file")
    out = out or os.path.splitext(source)[0] + ".pdf"
    tmp = tempfile.mkdtemp(prefix="stamp-")
    try:
        # Private LibreOffice profile in the scratch folder so parallel runs don't collide.
        profile_arg = "-env:UserInstallation=" + pathlib.Path(tmp, "lo-profile").as_uri()
        argv = ["soffice", profile_arg, "--headless", "--convert-to", "pdf", "--outdir", tmp, source]
        try:
            subprocess.run(argv, check=True, capture_output=True, timeout=180, shell=False)
        except FileNotFoundError:
            raise SystemExit("LibreOffice (soffice) is not on PATH; export the PDF from Word instead")
        rendered = os.path.join(tmp, os.path.splitext(os.path.basename(source))[0] + ".pdf")
        info = inspect(source)
        try:
            from pypdf import PdfReader, PdfWriter
            reader, writer = PdfReader(rendered), PdfWriter()
            writer.append(reader)
            meta = {"/Title": info["core"]["title"] or "", "/Subject": info["core"]["subject"] or "",
                    "/Keywords": info["core"]["keywords"] or "", "/Author": info["core"]["author"] or ""}
            meta.update({"/" + k.replace(".", ""): v for k, v in info["custom"].items() if k.startswith(PREFIX)})
            writer.add_metadata(meta)
            with open(out, "wb") as f:
                writer.write(f)
        except ImportError:
            shutil.copyfile(rendered, out)
            print("pypdf not installed: PDF keeps LibreOffice's title, subject and keywords only", file=sys.stderr)
        return out
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("stamp"); s.add_argument("--file", required=True); s.add_argument("--record", required=True)
    s.add_argument("--out"); s.add_argument("--parent"); s.add_argument("--prepared")
    s.add_argument("--footer", choices=("all", "first", "none"), default="all")
    i = sub.add_parser("inspect"); i.add_argument("--file", required=True)
    c = sub.add_parser("check"); c.add_argument("--file", required=True); c.add_argument("--expect-prepared")
    p = sub.add_parser("pdf"); p.add_argument("--file", required=True); p.add_argument("--out")
    a = ap.parse_args(argv)
    if a.cmd == "stamp":
        with open(a.record, encoding="utf8") as f:
            record = json.load(f)
        prepared = dt.date.fromisoformat(a.prepared) if a.prepared else None
        print(json.dumps(stamp(a.file, record, a.out, a.parent, prepared, a.footer), indent=1, ensure_ascii=False))
    elif a.cmd == "inspect":
        print(json.dumps(inspect(a.file), indent=1, ensure_ascii=False))
    elif a.cmd == "check":
        r = check(a.file, a.expect_prepared)
        print(json.dumps({"pass": r["pass"], "problems": r["problems"]}, indent=1, ensure_ascii=False))
        return 0 if r["pass"] else 1
    else:
        print(to_pdf(a.file, a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
