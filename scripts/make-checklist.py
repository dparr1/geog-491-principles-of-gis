#!/usr/bin/env python3
"""Build the student Semester Checklist page and its Word/PDF downloads.

    python3 scripts/make-checklist.py

Reads  data/schedule-spring-2027.json   (readings, exercises, capstone
                                          milestones, presentations)
       data/checklist-spring-2027.json  (setup and other
                                          course tasks)
       chapters/*.qmd                   (the "Estimated reading time" line)
Writes checklist.qmd                              (Course > Checklist page)
       downloads/geog491-spring-2027-checklist.docx (needs python-docx)
       downloads/geog491-spring-2027-checklist.pdf  (needs LibreOffice)

Everything is generated: when a date changes, edit the JSON (and rerun
scripts/make-schedule.py too), then run this script and commit the outputs.
The Cloudflare build does not run it. Run it from the repository root.

Ported from GEOG 370's scripts/make-checklist.py (December 2026): GEOG 491
has no learning experiments, and a capstone project whose milestones link to
Appendix A (capstone.qmd). Exams and projects whose dates are still "TBD" in
the JSON get no tasks; the page says they are still to come.

The page's checkboxes are saved in the student's own browser
(localStorage, key sds-checklist-<term>), so nothing is sent to the
server. Each task has a stable id made from its date and text, so a ticked
task stays ticked after the page is regenerated unless its text changes.
"""
import datetime as dt
import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHED = json.loads((ROOT / "data" / "schedule-spring-2027.json").read_text())
EXTRA = json.loads((ROOT / "data" / "checklist-spring-2027.json").read_text())
PAGE = ROOT / "checklist.qmd"
OUT = ROOT / "downloads"
BASENAME = "geog491-spring-2027-checklist"
SITE = "https://geog491.org"
YEAR = SCHED["year"]
TERM = SCHED["term"]
STORE_KEY = "gis-checklist-" + re.sub(r"\W+", "-", TERM.lower())

MONTHS = {m: i for i, m in enumerate(
    "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}


def parse_day(s):
    m = re.match(r"\w{3} (\w{3}) (\d{1,2})", s.strip())
    if not m:
        raise ValueError(f"can't read date {s!r}")
    return dt.date(YEAR, MONTHS[m.group(1)], int(m.group(2)))


def short(d):
    return f"{d:%a} {d:%b} {d.day}"


# ------------------------------------------------ chapters and read times
chapter_files = []
for line in (ROOT / "_quarto-site.yml").read_text().splitlines():
    m = re.match(r"\s*- (chapters/[\w-]+\.qmd)\s*$", line)
    if m and not re.search(r"-(quiz|exercise)\.qmd$|-extra-", m.group(1)):
        chapter_files.append(m.group(1))
CHAPTER = {i: f for i, f in enumerate(chapter_files, 1)}
MINUTES = {}
for f in chapter_files:
    m = re.search(r"Estimated reading time: about (\d+) minutes", (ROOT / f).read_text())
    if m:
        MINUTES[Path(f).stem] = int(m.group(1))


def chapter_minutes(n):
    return MINUTES.get(Path(CHAPTER[n]).stem) if n in CHAPTER else None


def html_link(qmd):
    return qmd.replace(".qmd", ".html")


# Category: (label on the page, filter group)
CATS = {
    "setup": "Setup",
    "course": "Course",
    "read": "Reading",
    "exercise": "Exercise",
    "project": "Project",
    "present": "Presentation",
    "exam": "Exam",
    "quad": "Quad",
    "experiment": "Experiment",
}
# Order of tasks on the same day: setup first, then things due before
# class, then things due after class.
CAT_ORDER = ["setup", "course", "read", "exam", "present", "project",
             "exercise", "quad", "experiment"]

tasks = []


def add(day, cat, text, detail="", link="", time="", order=None, when=""):
    tasks.append(dict(day=day, cat=cat, text=text, detail=detail,
                      link=link, time=time, when=when,
                      order=CAT_ORDER.index(cat) if order is None else order))


# ------------------------------------------------ tasks from the schedule
exams = {parse_day(e["day"]): e for e in SCHED["exams"] if e["day"] != "TBD"}
n_exams = len(SCHED["exams"])
n_projects = sum(p["project"].startswith("Project ") for p in SCHED["projects"])
exams_to_come = len(exams) < n_exams
projects_to_come = any(p["milestones"] == "TBD" for p in SCHED["projects"])
ex_ext = {e["name"]: e["extension"] for e in SCHED["exercises"]}
final = SCHED["final_slot"]
# The final exam slot is not published yet ("TBD"): sort it at the start of
# the exam period and show "Exam slot" instead of a date.
FINAL_TBD = final["day"] == "TBD"
final_day = dt.date(YEAR, 4, 28) if FINAL_TBD else parse_day(final["day"])
unit_quiz = {i: f"units/unit-{i}-quiz.html" for i in range(1, 8)
             if (ROOT / f"units/unit-{i}-quiz.qmd").exists()}

# Project kickoffs (from the milestone strings)
for i, p in enumerate(SCHED["projects"], 1):
    m = re.search(r"Kickoff (\w{3} \w{3} \d{1,2})", p["milestones"])
    if m:
        title = re.sub(r"^Project \d: ", "", p["project"])
        add(parse_day(m.group(1)), "project",
            f"Project {i} kickoff: {title}",
            f"In class. Read the Project {i} sheet and note every milestone date. "
            f"Draws on {p['draws_on']}.")

week_of = {}       # date -> index of the week it belongs to
weeks = []         # (title, anchor) in order
for wi, w in enumerate(SCHED["weeks"]):
    title = w["title"]
    anchor = "week-" + str(wi + 1)
    mm = re.match(r"Week (\d+)", title)
    if mm:
        anchor = f"week-{mm.group(1)}"
    elif "Spring Break" in title:
        anchor = "spring-break"
    elif "Final exam slot" in title:
        anchor = "final-slot"
    elif "Final exam period" in title:
        anchor = "final-period"
    weeks.append((title, anchor, w))

for wi, (title, anchor, w) in enumerate(weeks):
    for c in w.get("classes", []):
        if c["day"] == "TBD":
            continue
        day = parse_day(c["day"])
        week_of[day] = wi
        # Reading
        read = c.get("read", "")
        for r in [x.strip() for x in read.split(";") if x.strip()]:
            m = re.match(r"Ch (\d+) (.+?)(?:\s*\((.+)\))?$", r)
            if not m:
                add(day, "read", f"Read: {r}")
                continue
            n, name, note = int(m.group(1)), m.group(2), m.group(3)
            mins = chapter_minutes(n)
            half = re.match(r"(first|second) half", note or "")
            if half and mins:
                mins = round(mins / 2)
            detail = (f"About {mins} minutes. " if mins else "")
            detail += (note[0].upper() + note[1:] + ". ") if note and not half else "Read it before class. "
            detail += ("Then try the chapter quiz to check yourself."
                       if not half or half.group(1) == "second" else "")
            add(day, "read", f"Read Chapter {n}: {name}" + (f" ({half.group(0)})" if half else ""),
                detail.strip(),
                html_link(CHAPTER.get(n, "")), time="before class",
                )
            tasks[-1]["minutes"] = mins
        # Exam
        if day in exams:
            e = exams[day]
            units = re.findall(r"\d+", re.match(r"Units? ([\d and]+)", e["covers"]).group(1))
            # One unit links to its quiz; an exam on two units has no single page to link.
            q = unit_quiz.get(int(units[0])) if len(units) == 1 else None
            quizzes = " and ".join(f"Unit {u}" for u in units) + (" quiz" if len(units) == 1 else " quizzes")
            add(day, "exam", f"{e['exam']} in class ({e['covers']})",
                "30 minutes, at the start of class. "
                f"Practice with the {quizzes} and the chapter quizzes.", q or "", time="in class")
        # Presentation sessions
        ic = c.get("in_class", "")
        m = re.match(r"PRESENTATION SESSION (\d)", ic)
        if m:
            n = int(m.group(1))
            add(day, "present", f"Capstone Presentation Session {n}",
                "Everyone comes. If you present today, have your talk and slides ready "
                "before class (Appendix A, Milestone 6).", "capstone.html#sec-capstone-m6",
                time="in class")
        # Project talks (Project 1: a showcase) and the Project 3 repeat test
        m = re.match(r"\*\*Project (\d) (talks|showcase)", ic)
        if m:
            add(day, "present", f"Project {m.group(1)} {m.group(2)}",
                "Everyone comes. When it's your quad's turn, one member is drawn at random to "
                "present, so have your "
                + ("talk and slides" if m.group(2) == "talks" else "showcase file") + " ready.", "quad-handbook.html", time="in class")
        m = re.match(r"\*\*Project (\d) repeat test", ic)
        if m:
            add(day, "project", f"Project {m.group(1)} repeat test",
                "See the project sheet for what to bring.", time="in class")
        # Due items
        for due in c.get("due", []):
            m = re.match(r"Ex: (.+) \(Ch (\d+)\)$", due)
            if m:
                name, n = m.group(1), int(m.group(2))
                page = CHAPTER.get(n, "").replace(".qmd", "-exercise.qmd")
                ext = ex_ext.get(name, "")
                add(day, "exercise", f"Exercise due: {name} (Chapter {n})",
                    "About an hour. Turn it in on Canvas."
                    + (f" Free extension until {ext}, 5 pm." if ext else ""),
                    html_link(page) if (ROOT / page).exists() else "", time="5 pm")
                continue
            m = re.match(r"Capstone M(\d): (.+)$", due)
            if m:
                final_slot = c["class"] == "final"
                add(day, "project", f"Capstone Milestone {m.group(1)}: {m.group(2)}",
                    "See Appendix A, the Capstone Project Guide, for what to turn in. Turn it in on Canvas.",
                    f"capstone.html#sec-capstone-m{m.group(1)}",
                    time="start of slot" if final_slot else "5 pm")
                continue
            if due == "Reflection essay":
                add(day, "course", "Reflection essay",
                    "See the syllabus. Turn it in on Canvas.", "syllabus.html",
                    time="start of slot" if c["class"] == "final" else "5 pm")
                continue
            m = re.match(r"P(\d) Milestone (\d): (.+)$", due)
            if m:
                add(day, "project", f"Project {m.group(1)}, Milestone {m.group(2)}: {m.group(3)}",
                    "See the project sheet for what to turn in.", time="5 pm")
                continue
            m = re.match(r"PROJECT (\d) FINAL", due)
            if m:
                add(day, "project", f"Project {m.group(1)} final due",
                    "Turn in everything the project sheet lists on Canvas.",
                    time="5 pm")
                continue
            m = re.match(r"P(\d) peer evaluation", due)
            if m:
                add(day, "quad", f"Project {m.group(1)} peer evaluation (Form E)",
                    "Rate yourself and each quadmate on how well they supported the quad. "
                    "Confidential: only the instructor and TA see the ratings.", time="5 pm")
                continue
            if due.lower().startswith("consent"):
                add(day, "course", "Consent form and course survey",
                    "On geog491.org after you sign in. The consent form explains what the site stores and why.",
                    "privacy.html", time="5 pm")
                continue
            add(day, "course", due, time="5 pm")

# Extra tasks
for t in EXTRA["tasks"]:
    add(parse_day(t["day"]), t["cat"], t["text"], t.get("detail", ""),
        t.get("link", ""), t.get("time", ""), t.get("order"))

# Put every task in a week: the week of the nearest class day on or before it.
class_days = sorted(week_of)


def week_index(day):
    if day in week_of:
        return week_of[day]
    before = [d for d in class_days if d <= day]
    return week_of[before[-1]] if before else 0


for t in tasks:
    t["week"] = week_index(t["day"])
    key = f"{t['day']:%m%d}|{t['cat']}|{t['text']}"
    t["id"] = hashlib.sha1(key.encode()).hexdigest()[:10]
tasks.sort(key=lambda t: (t["day"], t["order"]))
ids = [t["id"] for t in tasks]
assert len(ids) == len(set(ids)), "two tasks share an id"

# ------------------------------------------------------------- the page
total_read = sum(t.get("minutes") or 0 for t in tasks)
n_ex = sum(t["cat"] == "exercise" for t in tasks)
n_read = len({re.sub(r" \((first|second) half\)$", "", t["text"]) for t in tasks if t["cat"] == "read"})
esc = html.escape


def is_external(link):
    return link.startswith("http")


def li(t):
    d = t["day"]
    when = esc(t["when"] or short(d)) + (f' · {esc(t["time"])}' if t["time"] else "")
    text = esc(t["text"])
    if t["link"]:
        attrs = ' target="_blank" rel="noopener"' if is_external(t["link"]) else ""
        text = f'<a href="{esc(t["link"])}"{attrs}>{text}</a>'
    detail = f'<span class="ck-detail">{esc(t["detail"])}</span>' if t["detail"] else ""
    mins = f' data-min="{t["minutes"]}"' if t.get("minutes") else ""
    return (f'<li class="ck-item ck-{t["cat"]}" data-id="{t["id"]}" data-cat="{t["cat"]}" '
            f'data-date="{d.isoformat()}"{mins}>'
            f'<input type="checkbox" id="ck-{t["id"]}" aria-labelledby="ck-{t["id"]}-t">'
            f'<div class="ck-body"><span class="ck-when">{when}</span> '
            f'<span class="ck-tag">{CATS[t["cat"]]}</span>'
            f'<span class="ck-text" id="ck-{t["id"]}-t">{text}</span>{detail}</div></li>')


out = []
w = out.append
w(f"""# Semester Checklist {{.unnumbered}}

```{{=html}}
<!--
  GENERATED by scripts/make-checklist.py from data/schedule-spring-2027.json,
  data/checklist-spring-2027.json and each chapter's reading-time line. Don't edit this
  page by hand: edit the JSON and rerun the script, which also rebuilds the
  Word and PDF downloads in downloads/. Public on geog491.org (PUBLIC_PAGES
  in assets/auth-gate.html). Styles: assets/checklist.css. Script:
  assets/checklist.js (ticks are saved in this browser only).
-->
```

Everything you need to do in GEOG 491 this semester, in order: what to read (and about how long it takes), what is due, exams, project and capstone milestones, presentations, and learning experiments. Recitation exercises are listed by their due dates; your recitation day (Monday or Thursday) is on the [Schedule](schedule.qmd#sec-recitations). Tick each task off as you finish it. Your ticks are saved in this browser on this device only; nothing is sent to the course.

Everything is due at **5 pm Eastern** unless it says otherwise, and exercises and capstone milestones are turned in on Canvas. Read each chapter **before** the class it is listed for. Dates can change: changes are announced in class and on Canvas, and this page and the [Schedule](schedule.qmd) are updated to match.

[Download the checklist (PDF)](downloads/{BASENAME}.pdf){{.btn .btn-primary .btn-sm role="button" download="{BASENAME}.pdf"}} [Download as Word (.docx)](downloads/{BASENAME}.docx){{.btn .btn-outline-primary .btn-sm role="button" download="{BASENAME}.docx"}}

```{{=html}}
<div id="ck-tools" class="ck-tools" data-store="{STORE_KEY}" hidden>
  <div class="ck-progress">
    <div class="ck-progress-text"><strong><span id="ck-done">0</span> of <span id="ck-total">{len(tasks)}</span></strong> tasks done</div>
    <div class="ck-bar" role="progressbar" aria-label="Tasks done" aria-valuemin="0" aria-valuemax="{len(tasks)}" aria-valuenow="0"><div id="ck-bar-fill"></div></div>
  </div>
  <div id="ck-next" class="ck-next" aria-live="polite"></div>
  <div class="ck-filters" role="group" aria-label="Show tasks">
    <button type="button" class="ck-filter" data-filter="all" aria-pressed="true">All</button>
    <button type="button" class="ck-filter" data-filter="read" aria-pressed="false">Readings</button>
    <button type="button" class="ck-filter" data-filter="exercise" aria-pressed="false">Exercises</button>
    <button type="button" class="ck-filter" data-filter="exam" aria-pressed="false">Exams</button>
    <button type="button" class="ck-filter" data-filter="project present quad" aria-pressed="false">Projects &amp; presentations</button>
    <button type="button" class="ck-filter" data-filter="experiment" aria-pressed="false">Experiments</button>
    <button type="button" class="ck-filter" data-filter="setup course" aria-pressed="false">Setup &amp; course</button>
  </div>
  <div class="ck-actions">
    <label class="ck-hide"><input type="checkbox" id="ck-hide-done"> Hide finished tasks</label>
    <button type="button" class="btn btn-outline-primary btn-sm" id="ck-jump">Go to this week</button>
    <button type="button" class="btn btn-outline-secondary btn-sm" id="ck-clear">Clear my ticks</button>
  </div>
</div>
```

## The semester at a glance {{#sec-glance}}

- **Readings:** {n_read} chapters, about {round(total_read / 60)} hours of reading in all (about {round(total_read / max(n_read, 1))} minutes a chapter). Reading times are estimates for a typical reader; yours may be shorter or longer.
- **Exercises:** {n_ex} lab exercises, about an hour each, done in your weekly recitation or on your own, usually due on Mondays. Each has a free 4-day extension (shown with the task).
- **Exams:** {n_exams} short exams, on paper and in class, one on each of Units 2 through 6. No written final exam. The chapter and unit quizzes are practice and don't count toward your grade.{' Exam dates are still to be announced and will be added to this list.' if exams_to_come else ''}
- **Projects:** {n_projects} projects with your quad's support.{' Topics and dates are still to be announced and will be added to this list.' if projects_to_come else ''}
- **Capstone:** your fourth project, in six milestones (Appendix A), with a talk in one of the 3 presentation sessions and the final files due at the start of the final exam slot.
- **Learning experiments:** three times this semester you design your own 4-week [learning experiment](learning-experiments.qmd), share it with your quad, and report back about four weeks later. Not graded.

""")

for wi, (title, anchor, wk) in enumerate(weeks):
    items = [t for t in tasks if t["week"] == wi]
    if not items and "Spring Break" not in title:
        continue
    heading = title.replace(" · ", " · ", 1)
    w(f"## {heading} {{#sec-{anchor}}}\n")
    if not items:
        w("No class and nothing due. Rest, or get ahead on reading.\n")
        continue
    w("```{=html}")
    w(f'<ul class="ck-list" data-week="{anchor}" '
      f'data-start="{min(t["day"] for t in items).isoformat()}" '
      f'data-end="{max(t["day"] for t in items).isoformat()}">')
    for t in items:
        w(li(t))
    w("</ul>")
    w("```\n")

w("""## Any time {#sec-any-time}

- **Resubmissions:** you can resubmit work up to 4 weeks after it was first due, and no later than the last day of class (2 tokens each; see [Revising work](grading.qmd#revising-work)).
- **Late work:** for exercises, projects, and capstone milestones, the first 4 days late are free; after that, late work costs tokens. After 13 days late it can't be turned in for the first time.
- **Stuck?** Try for 15 to 30 minutes, then ask: come to [office hours](office-hours.qmd) or ask your quad.

```{=html}
<script src="assets/checklist.js"></script>
```
""")
PAGE.write_text("\n".join(out))
print(f"wrote {PAGE.relative_to(ROOT)} ({len(tasks)} tasks)")

# ------------------------------------------------------- Word and PDF
try:
    from docx import Document
    from docx.enum.section import WD_ORIENT
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt, RGBColor, Inches
except ImportError:
    sys.exit("python-docx is not installed: page written, downloads skipped "
             "(pip install python-docx)")

NAVY = RGBColor(0x13, 0x29, 0x4B)
GRAY = RGBColor(0x4F, 0x5B, 0x66)
FONT = "Arial"
TAG_FILL = {   # light fills, matching assets/checklist.css
    "setup": "ECEDED", "course": "ECEDED", "read": "EDF5FB",
    "exercise": "E3EAF4", "project": "E0F0EF", "present": "E8F5E9",
    "exam": "FDECEC", "quad": "F6E9F2", "experiment": "FFF2DF",
}


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), fill)
    tcPr.append(sh)


def repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    trPr.append(el)


def no_split(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:cantSplit")
    el.set(qn("w:val"), "true")
    trPr.append(el)


def run(p, text, bold=False, size=None, color=None, italic=False):
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    r.font.name = FONT
    if size:
        r.font.size = Pt(size)
    if color is not None:
        r.font.color.rgb = color
    return r


doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
for side in ("left_margin", "right_margin"):
    setattr(sec, side, Inches(0.7))
sec.top_margin = sec.bottom_margin = Inches(0.6)
st = doc.styles["Normal"]
st.font.name = FONT
st.font.size = Pt(10)
st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
for name, size in (("Title", 22), ("Heading 1", 14), ("Heading 2", 12)):
    s = doc.styles[name]
    s.font.name = FONT
    s.font.size = Pt(size)
    s.font.color.rgb = NAVY
    s.font.bold = True

doc.core_properties.title = f"GEOG 491 {TERM} Semester Checklist"
doc.core_properties.author = "David Parr"

p = doc.add_paragraph(style="Title")
run(p, f"GEOG 491 Semester Checklist", bold=True, size=22, color=NAVY)
p = doc.add_paragraph()
run(p, f"Principles of GIS · {TERM} · ", size=11, color=GRAY)
run(p, f"Latest version: {SITE}/checklist.html", size=11, color=GRAY)
p = doc.add_paragraph()
run(p, "Tick each box as you finish. Everything is due at ")
run(p, "5 pm Eastern", bold=True)
run(p, " unless it says otherwise; exercises and projects go on Canvas. Read each "
       "chapter before the class it is listed for. Dates can change: changes are "
       "announced in class and on Canvas, and the website is always the latest version.")
p = doc.add_paragraph()
run(p, "At a glance: ", bold=True)
run(p, f"{n_read} chapters (about {round(total_read / 60)} hours of reading), {n_ex} exercises "
       "(about an hour each, free 4-day extension), "
       f"{n_exams} short in-class exams, {n_projects} projects, and a capstone "
       "(the fourth project) in six milestones with a talk in one of 3 presentation sessions. "
       "You also design three 4-week learning experiments and share them with your quad."
       + (" Exam and project dates are still to be announced."
          if exams_to_come or projects_to_come else ""))

WIDTHS = [Inches(0.4), Inches(1.05), Inches(1.0), Inches(4.65)]
for wi, (title, anchor, wk) in enumerate(weeks):
    items = [t for t in tasks if t["week"] == wi]
    if not items:
        if "Spring Break" in title:
            h = doc.add_paragraph(style="Heading 2")
            run(h, title, bold=True, size=12, color=NAVY)
            doc.add_paragraph("No class and nothing due.")
        continue
    h = doc.add_paragraph(style="Heading 2")
    run(h, title, bold=True, size=12, color=NAVY)
    h.paragraph_format.keep_with_next = True
    tbl = doc.add_table(rows=1, cols=4)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    for i, col in enumerate(tbl.columns):   # LibreOffice reads the grid
        col.width = WIDTHS[i]
    hdr = tbl.rows[0]
    repeat_header(hdr)
    for i, label in enumerate(["✓", "When", "Type", "Task"]):
        c = hdr.cells[i]
        c.width = WIDTHS[i]
        shade(c, "13294B")
        run(c.paragraphs[0], label, bold=True, size=9, color=RGBColor(255, 255, 255))
    for t in items:
        row = tbl.add_row()
        no_split(row)
        cells = row.cells
        for i in range(4):
            cells[i].width = WIDTHS[i]
        cp = cells[0].paragraphs[0]
        cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run(cp, "☐", size=14)
        run(cells[1].paragraphs[0], t["when"] or short(t["day"]), bold=True, size=9)
        if t["time"]:
            run(cells[1].add_paragraph(), t["time"], size=8.5, color=GRAY)
        shade(cells[2], TAG_FILL[t["cat"]])
        run(cells[2].paragraphs[0], CATS[t["cat"]], size=9)
        tp = cells[3].paragraphs[0]
        run(tp, t["text"], bold=True, size=9.5)
        if t["detail"]:
            run(cells[3].add_paragraph(), t["detail"], size=8.5, color=GRAY)
    doc.add_paragraph()

h = doc.add_paragraph(style="Heading 2")
run(h, "Any time", bold=True, size=12, color=NAVY)
for line in [
    "Resubmissions: up to 4 weeks after the work was first due, and no later than the last day of class (2 tokens each).",
    "Late work: the first 4 days late are free; after that it costs tokens. After 13 days late it can't be turned in for the first time.",
    "Stuck? Try for 15 to 30 minutes, then ask: office hours or a classmate.",
]:
    doc.add_paragraph(line, style="List Bullet")

footer = sec.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
run(footer, f"GEOG 491 {TERM} Semester Checklist · {SITE}/checklist.html", size=8, color=GRAY)

OUT.mkdir(exist_ok=True)
docx_path = OUT / f"{BASENAME}.docx"
doc.save(docx_path)
print(f"wrote {docx_path.relative_to(ROOT)}")

soffice = shutil.which("soffice") or shutil.which("libreoffice")
if not soffice:
    sys.exit("LibreOffice not found: PDF not rebuilt")
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", tmp,
                    str(docx_path)], check=True, capture_output=True)
    shutil.move(str(Path(tmp) / f"{BASENAME}.pdf"), OUT / f"{BASENAME}.pdf")
print(f"wrote downloads/{BASENAME}.pdf")
