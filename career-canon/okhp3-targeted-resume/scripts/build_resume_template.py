#!/usr/bin/env python3
"""Build the placeholder résumé template used by the résumé skills.

    python3 build_resume_template.py --out resume-template.docx

The template is kept as code, not as a binary file, so security scanners and
reviewers can read every line of it. Build it once into your private résumé
folder and reuse it.

Single column, contact in the body, standard headings, no tables, text boxes or
images, and a footer line that resume_stamp.py fills with the prepared date and
page numbers. Every value is a [placeholder]; the template holds no person's data.
"""
import argparse, datetime as dt, os, sys
import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, Inches, RGBColor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import resume_stamp as S  # noqa: E402

FIXED = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)


def build(out):
    d = docx.Document()
    sec = d.sections[0]
    sec.page_width, sec.page_height = Inches(8.5), Inches(11)
    for side in ("left_margin", "right_margin"):
        setattr(sec, side, Inches(0.75))
    sec.top_margin = sec.bottom_margin = Inches(0.6)
    normal = d.styles["Normal"]
    normal.font.name, normal.font.size = "Calibri", Pt(10.5)
    normal.paragraph_format.space_after = Pt(2)
    for name, size in (("Heading 1", 12), ("Heading 2", 10.5)):
        st = d.styles[name]
        st.font.name, st.font.size, st.font.bold = "Calibri", Pt(size), True
        st.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
        st.paragraph_format.space_before, st.paragraph_format.space_after = Pt(8), Pt(2)

    def para(text, style=None, bold=False, size=None, center=False):
        p = d.add_paragraph(style=style)
        r = p.add_run(text); r.bold = bold
        if size:
            r.font.size = Pt(size)
        if center:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        return p

    para("[Full Name]", bold=True, size=18, center=True)
    para("[City, ST] · [Phone] · [Email] · [LinkedIn URL] · [Portfolio URL]", center=True, size=9.5)
    para("[Target title exactly as posted] | [Two or three strengths the posting asks for]", bold=True, center=True)
    d.add_paragraph("Summary", style="Heading 1")
    para("[Three sentences in the candidate's own voice: who they are for this role, the signature result with "
         "its number and scope, and the bridge from their background to the posting's main problem.]")
    d.add_paragraph("Experience", style="Heading 1")
    for _ in range(2):
        para("[Employer as named at the time (current name)] · [City, ST]", style="Heading 2")
        para("[Title] · [Mon YYYY] – [Mon YYYY or Present]", bold=False)
        for b in ("[Action verb + what changed + measured result + scope, sourced from the evidence canon.]",
                  "[Honestly scoped work: pilot, prototype, proposed or rollout underway where that is the truth.]",
                  "[A result that maps to a stated requirement of this posting.]"):
            d.add_paragraph(b, style="List Bullet")
    d.add_paragraph("Earlier Experience", style="Heading 1")
    para("[Employer, Title, YYYY – YYYY; one line each for roles older than 10 to 15 years.]")
    d.add_paragraph("Education and Credentials", style="Heading 1")
    para("[Degree, School, Year] · [Active credential, Issuer, Year]")
    d.add_paragraph("Skills", style="Heading 1")
    para("[Grouped skills the candidate can back up, using the posting's own nouns where true.]")

    S.stamp_footer(d, FIXED.date(), "all")
    for p in d.sections[0].footer.paragraphs:
        if p.text.startswith(S.FOOTER_STYLE_MARK):
            p.runs[0].text = "Prepared [Mon D, YYYY]"
    cp = d.core_properties
    cp.author = cp.last_modified_by = cp.title = cp.subject = cp.keywords = cp.comments = ""
    cp.category, cp.created, cp.modified, cp.revision = "Résumé template", FIXED, FIXED, 1
    with open(out, "xb") as target:
        d.save(target)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="New template path in the verified destination")
    print(build(ap.parse_args().out))
