import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter

wb = openpyxl.Workbook()

# ---------- Tracker sheet ----------
ws = wb.active
ws.title = "Tracker"

FONT = "Arial"
header_font = Font(name=FONT, bold=True, color="FFFFFF", size=11)
header_fill = PatternFill("solid", fgColor="1F4E78")
example_font = Font(name=FONT, italic=True, color="808080", size=10)
body_font = Font(name=FONT, size=10)
legend_font = Font(name=FONT, italic=True, color="808080", size=9)
thin = Side(style="thin", color="D9D9D9")
border = Border(left=thin, right=thin, top=thin, bottom=thin)

headers = [
    "Repo name", "Local path", "Date run", "Clarity verdict",
    "AGENTS.md status", "CLAUDE.md status", "Dependency/CI flags", "Notes",
]
widths = [24, 34, 12, 16, 18, 18, 34, 40]

for i, (h, w) in enumerate(zip(headers, widths), start=1):
    c = ws.cell(row=1, column=i, value=h)
    c.font = header_font
    c.fill = header_fill
    c.alignment = Alignment(vertical="center", wrap_text=True)
    ws.column_dimensions[get_column_letter(i)].width = w

ws.freeze_panes = "A3"
ws.row_dimensions[1].height = 30

# Legend row (row 2, marked clearly, not real data)
example = [
    "askjamie-repo-organizer", "~/Projects/askjamie-repo-organizer", "2026-09-17",
    "CLEAR", "created", "patched",
    "No lockfile for pip deps; CI workflow references a deleted 'staging' branch",
    "EXAMPLE ROW — delete before logging real runs. Paste each report's tracker line here.",
]
for i, val in enumerate(example, start=1):
    c = ws.cell(row=2, column=i, value=val)
    c.font = example_font
    c.border = border

for i in range(1, len(headers) + 1):
    ws.cell(row=1, column=i).border = border

# Data validation dropdowns for status-style columns
dv_clarity = DataValidation(type="list", formula1='"CLEAR,AMBIGUOUS,NEEDS INPUT"', allow_blank=True)
dv_status = DataValidation(type="list", formula1='"created,patched,ok,missing-unaddressed"', allow_blank=True)
ws.add_data_validation(dv_clarity)
ws.add_data_validation(dv_status)
dv_clarity.add("D3:D200")
dv_status.add("E3:E200")
dv_status.add("F3:F200")

# Apply body font/border to the working range so pasted rows look consistent
for r in range(3, 201):
    for c_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=r, column=c_idx)
        cell.font = body_font
        cell.border = border

# ---------- Summary sheet ----------
ws2 = wb.create_sheet("Summary")
ws2.column_dimensions["A"].width = 30
ws2.column_dimensions["B"].width = 14

title = ws2.cell(row=1, column=1, value="Project Doc-Seed Sweep — Summary")
title.font = Font(name=FONT, bold=True, size=14)
ws2.merge_cells("A1:B1")

rows = [
    ("Total repos in scope", 96),
    ("Repos logged", "=COUNTA(Tracker!A3:A200)"),
    ("Remaining", "=B3-B4"),
    ("Clarity: CLEAR", '=COUNTIF(Tracker!D3:D200,"CLEAR")'),
    ("Clarity: AMBIGUOUS", '=COUNTIF(Tracker!D3:D200,"AMBIGUOUS")'),
    ("Clarity: NEEDS INPUT", '=COUNTIF(Tracker!D3:D200,"NEEDS INPUT")'),
    ("AGENTS.md created", '=COUNTIF(Tracker!E3:E200,"created")'),
    ("AGENTS.md patched", '=COUNTIF(Tracker!E3:E200,"patched")'),
    ("CLAUDE.md created", '=COUNTIF(Tracker!F3:F200,"created")'),
    ("CLAUDE.md patched", '=COUNTIF(Tracker!F3:F200,"patched")'),
    ("Repos with dependency/CI flags", '=COUNTIF(Tracker!G3:G200,"?*")'),
]
r = 3
for label, val in rows:
    lc = ws2.cell(row=r, column=1, value=label)
    lc.font = Font(name=FONT, size=11)
    vc = ws2.cell(row=r, column=2, value=val)
    vc.font = Font(name=FONT, size=11, bold=True)
    vc.alignment = Alignment(horizontal="center")
    r += 1

note = ws2.cell(row=r + 1, column=1,
    value="Formulas read the Tracker sheet, rows 3-200 (row 2 is the example row, excluded). "
          "Log each repo's tracker line from Section 6 of the audit as one new row in Tracker starting at row 3.")
note.font = legend_font
note.alignment = Alignment(wrap_text=True)
ws2.merge_cells(f"A{r+1}:H{r+3}")
ws2.row_dimensions[r+1].height = 40

wb.save("project-doc-audit-tracker.xlsx")
print("saved")
