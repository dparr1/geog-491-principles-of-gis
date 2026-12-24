#!/usr/bin/env python3
"""Build the course schedule page and the two section calendars from one data file.

    python3 scripts/make-schedule.py

Reads  data/schedule-spring-2027.json        (made from the semester plan)
Writes schedule.qmd                           (Course > Schedule page)
       calendar/geog491-spring-2027-601.ics   (Section 601, Monday recitation)
       calendar/geog491-spring-2027-602.ics   (Section 602, Thursday recitation)

Everything is generated: edit the JSON, then run this script (and
scripts/make-checklist.py) from the repository root. Standard library only.

Ported from GEOG 491's scripts/make-schedule.py (December 2026). As in
GEOG 491, each student is in one recitation section, so each section gets its
own calendar with every class and due date plus only its own recitation.
GEOG 491 differences: Monday (601) and Thursday (602) recitations, one laptop
day a week ("laptop": true on a class), a capstone project on top of the quad projects, and a final exam slot
that is already published. An exam or project whose dates are still "TBD" in
the JSON is announced as to come, and left out of the tables and calendars. The data file is made by plan491.py (kept out of the repo).
Recitations without a start time in the JSON are all-day events until the
times are set. While "draft" is true, the page says so at the top.

Each .ics keeps a stable UID for every event, so when a date changes and the
file is regenerated, subscribed calendars move the event instead of adding a
second copy.
"""
import datetime as dt
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "schedule-spring-2027.json"
PAGE = ROOT / "schedule.qmd"
SITE = "https://geog491.org"
PAGE_URL = f"{SITE}/schedule.html"
TZ = "America/New_York"
SECTIONS = ("601", "602")


def ics_path(sec):
    return ROOT / "calendar" / f"geog491-spring-2027-{sec}.ics"


def ics_url(sec):
    return f"{SITE}/calendar/geog491-spring-2027-{sec}.ics"


d = json.loads(DATA.read_text())
YEAR = d["year"]

# --------------------------------------------------------------- helpers
MONTHS = {m: i for i, m in enumerate(
    "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}


def parse_day(s):
    """'Wed Jan 6' -> date, or None for 'TBD' / 'none'."""
    m = re.match(r"\w{3} (\w{3}) (\d{1,2})", (s or "").strip())
    return dt.date(YEAR, MONTHS[m.group(1)], int(m.group(2))) if m else None


NUMBER = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight"]


def hm(s):
    h, m = s.split(":")
    return dt.time(int(h), int(m))


def long_day(day):
    return f"{day:%A}, {day:%B} {day.day}" if day else "Date to be announced"


def clock(t):
    s = f"{t.hour % 12 or 12}" + (f":{t.minute:02d}" if t.minute else "")
    return s + (" am" if t.hour < 12 else " pm")


# Chapter number -> page, in book order (from _quarto-site.yml).
chapter_files = []
for line in (ROOT / "_quarto-site.yml").read_text().splitlines():
    m = re.match(r"\s*- (chapters/[\w-]+\.qmd)\s*$", line)
    if m and not re.search(r"-(quiz|exercise)\.qmd$|-extra-", m.group(1)):
        chapter_files.append(m.group(1))
CHAPTER = {i: f for i, f in enumerate(chapter_files, 1)}
HAS_EXERCISE = {i for i, f in CHAPTER.items()
                if (ROOT / f.replace(".qmd", "-exercise.qmd")).exists()}


def link_chapters(text):
    """Turn 'Ch 3 Location and Coordinate Systems' into a link to chapter 3."""
    def rep(m):
        n = int(m.group(1))
        return f"[{m.group(0)}]({CHAPTER[n]})" if n in CHAPTER else m.group(0)
    return re.sub(r"Ch (\d+) [^;(]+?(?=\s*(;|\(|$))", rep, text)


def link_exercise(text, prefix="Exercise: "):
    """'Ex: Census Data (Ch 9)' -> link to the Chapter 9 exercise page.
    Several exercises can be joined with '; '."""
    if "; " in text:
        return "; ".join(link_exercise(x, prefix) for x in text.split("; "))
    m = re.match(r"Capstone M(\d): (.+)$", text)
    if m:
        return f"[Capstone Milestone {m.group(1)}](capstone.qmd#sec-capstone-m{m.group(1)}): {m.group(2)}"
    m = re.match(r"Ex: (.+) \(Ch (\d+)\)$", text)
    if not m:
        return text
    n = int(m.group(2))
    if n in HAS_EXERCISE:
        page = CHAPTER[n].replace(".qmd", "-exercise.qmd")
        return f"{prefix}[{m.group(1)}]({page}) (Ch {n})"
    return f"{prefix}{m.group(1)} (Ch {n})"


def due_text(text):
    """'P1 Milestone 1: ...', 'PROJECT 1 FINAL' and 'P1 peer evaluation (Form E)'
    in the JSON, written out in full for the page and the calendars."""
    text = re.sub(r"^P(\d) Milestone (\d)", r"Project \1 Milestone \2", text)
    text = re.sub(r"^PROJECT (\d) FINAL$", r"Project \1 final", text)
    return re.sub(r"^P(\d) peer evaluation", r"Project \1 peer evaluation", text)


def md_cell(s):
    return s.replace("|", "\\|")


meets = d["meets"]
start, end = hm(meets["start"]), hm(meets["end"])
due_t = hm(d["due_time"])
recs = d["recitations"]

# ------------------------------------------------------------------ page
out = []
w = out.append
w("""# Schedule {.unnumbered}

```{=html}
<!--
  GENERATED by scripts/make-schedule.py from data/schedule-spring-2027.json.
  Don't edit this page by hand: edit the JSON and rerun the script, which
  also rebuilds the section calendars in calendar/.
  Public on geog491.org (PUBLIC_PAGES in assets/auth-gate.html).
-->
```
""")
if d.get("draft"):
    w("""::: {.callout-warning appearance="simple"}
**Draft.** This is the working plan for Spring 2027. Any date here can change before the semester starts.
:::
""")
w(f"This is the day-by-day plan for GEOG 491 in {d['term']}. We meet "
  f"**{meets['days']}, {clock(start)} to {clock(end)}** ({meets['location']}), and "
  f"you also have **one recitation a week** in {recs['601']['location']}: Section 601 on "
  f"Mondays, {clock(hm(recs['601']['start']))} to {clock(hm(recs['601']['end']))}, or Section 602 on "
  f"Thursdays, {clock(hm(recs['602']['start']))} to {clock(hm(recs['602']['end']))}, with the teaching "
  "assistant. Read each chapter *before* the class it is listed for: class time is for "
  "activities, discussion, and workshops, not lecture. Everything is due at **5 pm Eastern** "
  "on the day listed unless it says otherwise.\n")
w("Dates can change. Changes are announced in class and on Canvas, and this page and the "
  "calendars below are updated to match.\n")
w("Want a to-do list instead? The [Semester Checklist](checklist.qmd) lists every reading "
  "(with about how long it takes), exercise, exam, and capstone task in order, with boxes to "
  "tick off and a printable PDF.\n")

cal_rows = "\n".join(
    f"| **Section {s}** ({recs[s]['day']} recitation) | <{ics_url(s)}> | "
    f"[Subscribe on this device]({ics_url(s).replace('https://', 'webcal://')}){{.btn .btn-primary .btn-sm role=\"button\"}} "
    f"[Download .ics](calendar/geog491-spring-2027-{s}.ics){{.btn .btn-outline-primary .btn-sm role=\"button\" download=\"geog491-spring-2027-{s}.ics\"}} |"
    for s in SECTIONS)
w(f"""## Add the schedule to your calendar {{#sec-calendar}}

Subscribe once and every class, presentation, and due date appears in your own calendar, along with **your own recitation**. Pick the calendar for your section (it's in ConnectCarolina). If a date changes, your calendar updates by itself (Google can take up to a day to notice).

| Your section | Calendar link | |
|:--|:--|:--|
{cal_rows}

::: {{.panel-tabset}}

## Google Calendar

1. Copy your section's calendar link above.
2. On a computer, open [Google Calendar](https://calendar.google.com).
3. Next to **Other calendars** on the left, click **+**, then **From URL**.
4. Paste the link and click **Add calendar**.

It then shows up on your phone too. If it doesn't, open the Google Calendar app's settings, tap the GEOG 491 calendar, and turn on **Sync**.

## Outlook

**Outlook on the web or the new Outlook (UNC Microsoft 365):**

1. Copy your section's calendar link above.
2. Open the **Calendar**, then choose **Add calendar** and **Subscribe from web**.
3. Paste the link, name it "GEOG 491", and click **Import**.

**Classic Outlook for Windows:** in the Calendar, choose **Add Calendar**, then **From Internet**, paste the link, and click **OK**.

## Apple Calendar

**iPhone or iPad:** tap **Subscribe on this device** for your section, then **Subscribe**. Or go to **Settings**, **Apps**, **Calendar**, **Calendar Accounts**, **Add Account**, **Other**, **Add Subscribed Calendar**, and paste the link.

**Mac:** in Calendar, choose **File**, then **New Calendar Subscription**, paste the link, and click **Subscribe**. Set **Auto-refresh** to every day so changes show up.

:::

Downloading the .ics file and importing it adds a copy that **won't** update when dates change, so subscribe with the link if you can.
""")

w("## At a glance {#sec-glance}\n")
dated = [p for p in d["projects"] if p["milestones"] != "TBD"]
n_projects = sum(p["project"].startswith("Project ") for p in d["projects"])
w("### Projects, capstone, and presentations\n")
w(f"You do **{NUMBER[n_projects]} projects** with the support of your [quad](quad-handbook.qmd)."
  + ("" if len(dated) == len(d["projects"]) else
     " Their topics, milestones, and presentation dates are still to be announced and will be "
     "posted here.")
  + "\n")
w("The capstone is your own project, built in six milestones across the semester (see the "
  "[Capstone Project Guide](capstone.qmd)). Everyone presents in one of the three presentation "
  "sessions at the end of classes.\n")
w("| Project | Draws on | Milestones | Presentations |")
w("|:--|:--|:--|:--|")
for p in dated:
    w(f"| **{md_cell(p['project'])}** | {md_cell(p['draws_on'])} | "
      f"{md_cell(p['milestones'])} | {md_cell(p['presentation'])} |")
w("")
w("### Exams and the final exam slot\n")
exams = [e for e in d["exams"] if parse_day(e["day"])]
w(f"There are **{NUMBER[len(d['exams'])]} short exams**, on paper and in class, one on each of Units 2 through 6."
  + ("" if len(exams) == len(d["exams"]) else
     " Their dates and what each one covers are still to be announced and will be posted here.")
  + "\n")
if exams:
    w("| Exam | Date | Covers |")
    w("|:--|:--|:--|")
    for e in exams:
        w(f"| **{e['exam']}** | {long_day(parse_day(e['day']))} | {e['covers']} |")
    w("")
fsl = d["final_slot"]
w("The chapter and unit quizzes on this site are practice for the exams and don't count toward "
  "your grade. There is no written final exam: the capstone's final "
  f"files are due at the start of our final exam slot, **{long_day(parse_day(fsl['day']))}, "
  f"{clock(hm(fsl['start']))} to {clock(hm(fsl['end']))}** ({fsl['location']}).\n")

w("## Recitations and exercises {#sec-recitations}\n")
w("You are in **one** recitation section, and both sections do the same lab each week. "
  "You do one lab exercise in recitation with the TA, and some weeks a second exercise on your "
  "own. Every exercise is in ArcGIS Pro, which is installed on the recitation computers, "
  "except the Chapter 19 lab, which is in ArcGIS Online. Exercises are due at **5 pm** on the Monday after your recitation week (when that Monday "
  "is a holiday, the next class day), and each has a free, no-penalty **4-day extension**. "
  "There is no recitation in Week 1, in spring break, or in the last week. Section 601 has no "
  "recitation on Martin Luther King Jr. Day (Week 3) or the February Well-Being Day (Week 6), "
  "and Section 602 has none on the March Well-Being Day (Week 11): those weeks, do the lab "
  "on your own.\n")
w("| Week | Mon (601) | Thu (602) | In recitation | On your own | Due (5 pm) |")
w("|:-:|:--|:--|:--|:--|:--|")
for r in d["recitation_weeks"]:
    w("| " + " | ".join(md_cell(x) for x in (
        r["week"], r["mon"], r["thu"], link_exercise(r["in_rec"], ""),
        link_exercise(r["own"], "") if r["own"] else "", r["due"])) + " |")
w("")

w("## Day by day {#sec-days}\n")
w("Exams, project presentations, and capstone presentation sessions are highlighted. One class a week is a "
  "**laptop day**: usually Monday, or another day when there is no Monday class or it has an exam.\n")
for wk in d["weeks"]:
    w(f"### {wk['title']}\n")
    if not wk["classes"]:
        w("No class and nothing due.\n")
    for c in wk["classes"]:
        day = parse_day(c["day"])
        inc = c["in_class"]
        kind = (" .sds-exam" if re.match(r"EXAM \d", inc)
                else " .sds-present" if re.match(r"PRESENTATION|\*\*Project \d (talks|showcase)", inc)
                else "")
        inc = re.sub(r"^(EXAM \d|PRESENTATION SESSION \d)", r"**\1**", inc)
        final = c["class"] == "final"
        fsl = d["final_slot"]
        when = long_day(day) if day else "Final exam slot"
        sub = (f"Final exam slot, {clock(hm(fsl['start']))} to {clock(hm(fsl['end']))}"
               if final and fsl.get("start") else
               "Date and time to be published" if final else f"Class {c['class']}")
        w(f"::: {{.sds-class{kind}}}")
        w(f"[{when}]{{.sds-class-day}} [{sub}]{{.sds-class-n}}\n")
        w(f"**{'In the slot' if final else 'In class'}:** {inc}\n")
        if c.get("laptop"):
            w("**Laptop day:** bring your laptop to class.\n")
        if c["read"]:
            w(f"**Read before class:** {link_chapters(c['read'])}\n")
        if c["due"]:
            items = "; ".join(link_exercise(due_text(x)) for x in c["due"])
            w(f"**{'Due at the start' if final else 'Due by 5 pm'}:** {items}\n")
        w(":::\n")

w("## Exercise due dates {#sec-exercises}\n")
w("Each exercise takes about an hour and is due at **5 pm** on the date below. Every exercise "
  "has a free, no-penalty **4-day extension**; after that, late work costs 2, 4, then 8 tokens. "
  "Projects and capstone milestones follow the same late policy "
  "(see [Late work](grading.qmd#late-work)).\n")
w("| # | Exercise | Chapter | Where | Due (5 pm) | Free extension until (5 pm) |")
w("|:-:|:--|:--|:--|:--|:--|")
for x in d["exercises"]:
    n = int(x["chapter"].split()[-1])
    name = x["name"]
    if n in HAS_EXERCISE:
        name = f"[{name}]({CHAPTER[n].replace('.qmd', '-exercise.qmd')})"
    w(f"| {x['n']} | {name} | {x['chapter']} | {x['where'].capitalize()} | {x['due']} | {x['extension']} |")
w("")
PAGE.write_text("\n".join(out))

# ------------------------------------------------------------------- ics
def esc(s):
    return (s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,")
             .replace("\n", "\\n"))


def fold(line):
    """RFC 5545: lines are at most 75 octets; continuation lines start with a space."""
    b = line.encode("utf-8")
    if len(b) <= 75:
        return line
    parts, cur = [], b""
    for ch in line:
        e = ch.encode("utf-8")
        if len(cur) + len(e) > (75 if not parts else 74):
            parts.append(cur.decode("utf-8"))
            cur = b""
        cur += e
    parts.append(cur.decode("utf-8"))
    return "\r\n ".join(parts)


def local(day, t):
    return f"TZID={TZ}:{day:%Y%m%d}T{t:%H%M}00"


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def plain(s):
    return re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s).replace("**", "")


STAMP = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
ext = {x["name"]: x["extension"] for x in d["exercises"]}

VTIMEZONE = """BEGIN:VTIMEZONE
TZID:America/New_York
X-LIC-LOCATION:America/New_York
BEGIN:DAYLIGHT
TZOFFSETFROM:-0500
TZOFFSETTO:-0400
TZNAME:EDT
DTSTART:19700308T020000
RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=2SU
END:DAYLIGHT
BEGIN:STANDARD
TZOFFSETFROM:-0400
TZOFFSETTO:-0500
TZNAME:EST
DTSTART:19701101T020000
RRULE:FREQ=YEARLY;BYMONTH=11;BYDAY=1SU
END:STANDARD
END:VTIMEZONE""".splitlines()


def short_summary(c):
    t = c["in_class"]
    m = re.match(r"EXAM (\d)", t)
    if m:
        return f"GEOG 491: Exam {m.group(1)} (first 30 min, on paper); {c['title']}"
    m = re.match(r"PRESENTATION SESSION (\d)", t)
    if m:
        return f"GEOG 491: Capstone Presentation Session {m.group(1)}"
    m = re.match(r"\*\*(Project \d (?:talks|showcase))", t)
    if m:
        return f"GEOG 491: {m.group(1)}; {c['title']}"
    if c["class"] == "final":
        return "GEOG 491: Final exam slot (capstone final files due)"
    return f"GEOG 491: {c['title']}"


def build_ics(sec):
    events = []

    def event(uid, summary, start_line, end_line, desc="", location="", transp=None):
        ev = ["BEGIN:VEVENT", f"UID:{uid}@geog491.org", f"DTSTAMP:{STAMP}",
              start_line, end_line, f"SUMMARY:{esc(summary)}"]
        if location:
            ev.append(f"LOCATION:{esc(location)}")
        if desc:
            ev.append(f"DESCRIPTION:{esc(desc)}")
        ev.append(f"URL:{PAGE_URL}")
        if transp:
            ev.append(f"TRANSP:{transp}")
        ev.append("END:VEVENT")
        events.extend(ev)

    def deadline(item, day, at):
        start_t = (dt.datetime.combine(day, at) - dt.timedelta(minutes=30)).time()
        m = re.match(r"Ex: (.+) \(Ch (\d+)\)$", item)
        if m:
            what = f"Exercise: {m.group(1)} (Ch {m.group(2)})"
            more = (f"Free, no-penalty extension until 5 pm {ext.get(m.group(1), '')}. "
                    "After that, late work costs 2, 4, then 8 tokens.")
        elif item.startswith("Capstone"):
            what = item
            more = f"See the Capstone Project Guide: {SITE}/capstone.html"
        else:
            what = due_text(item)
            more = "See the Schedule page."
        event(f"due-{slug(item)}-{day:%Y%m%d}", f"GEOG 491 due {clock(at)}: {what}",
              "DTSTART;" + local(day, start_t), "DTEND;" + local(day, at),
              f"Due by {clock(at)} on {long_day(day)}. {more}\n\nFull schedule: {PAGE_URL}",
              transp="TRANSPARENT")

    for wk in d["weeks"]:
        for c in wk["classes"]:
            day = parse_day(c["day"])
            if not day:          # final exam slot: added once UNC publishes it
                continue
            desc = [f"In class: {plain(c['in_class'])}"]
            if c.get("laptop"):
                desc.append("Laptop day: bring your laptop to class.")
            if c["read"]:
                desc.append(f"Read before class: {c['read']}")
            if c["due"]:
                desc.append("Due today by 5 pm: " + "; ".join(due_text(x) for x in c["due"]))
            desc.append(f"Full schedule: {PAGE_URL}")
            summary = short_summary(c)
            if c["class"] == "final":
                fsl = d["final_slot"]
                s_t, e_t, loc = hm(fsl["start"]), hm(fsl["end"]), fsl["location"]
            else:
                s_t, e_t, loc = start, end, meets["location"]
            event(f"class-{day:%Y%m%d}", summary, "DTSTART;" + local(day, s_t),
                  "DTEND;" + local(day, e_t), "\n\n".join(desc), loc)
            for item in c["due"]:
                deadline(item, day, s_t if c["class"] == "final" else due_t)

    r = recs[sec]
    key = r["key"]
    for rw in d["recitation_weeks"]:
        day = parse_day(rw[key])
        if not day:
            continue
        what = (plain(link_exercise(rw["in_rec"], "")) if rw["in_rec"].startswith("Ex:")
                else rw["in_rec"])
        desc = [f"Recitation {sec}, in the computer lab with the TA. In recitation: {what}."]
        if rw["own"]:
            desc.append(f"On your own this week: {plain(link_exercise(rw['own'], ''))}.")
        desc.append(f"Due (5 pm): {rw['due']}.")
        if rw.get("note"):
            desc.append(rw["note"])
        desc.append(f"Full schedule: {PAGE_URL}#sec-recitations")
        summary = f"GEOG 491 recitation {sec}: {what}"
        if r["start"]:
            s_line = "DTSTART;" + local(day, hm(r["start"]))
            e_line = "DTEND;" + local(day, hm(r["end"]))
        else:
            s_line = f"DTSTART;VALUE=DATE:{day:%Y%m%d}"
            e_line = f"DTEND;VALUE=DATE:{day + dt.timedelta(days=1):%Y%m%d}"
        event(f"rec{sec}-{day:%Y%m%d}", summary, s_line, e_line, "\n\n".join(desc),
              r["location"], transp=None if r["start"] else "TRANSPARENT")

    for nc in d["no_class"]:
        a, b = parse_day(nc["start"]), parse_day(nc["end"]) + dt.timedelta(days=1)
        event(f"noclass-{a:%Y%m%d}", f"GEOG 491: {nc['what']}",
              f"DTSTART;VALUE=DATE:{a:%Y%m%d}", f"DTEND;VALUE=DATE:{b:%Y%m%d}",
              f"Full schedule: {PAGE_URL}", transp="TRANSPARENT")

    lines = ["BEGIN:VCALENDAR", "VERSION:2.0",
             f"PRODID:-//GEOG 491//Course schedule {sec}//EN", "CALSCALE:GREGORIAN",
             "METHOD:PUBLISH", f"X-WR-CALNAME:GEOG 491 {d['term']} ({sec})",
             f"X-WR-CALDESC:{esc(f'GEOG 491 Principles of GIS, Section {sec}: classes, recitations, presentations and due dates. ' + PAGE_URL)}",
             f"X-WR-TIMEZONE:{TZ}",
             "REFRESH-INTERVAL;VALUE=DURATION:PT12H", "X-PUBLISHED-TTL:PT12H",
             *VTIMEZONE, *events, "END:VCALENDAR"]
    p = ics_path(sec)
    p.parent.mkdir(exist_ok=True)
    p.write_bytes(("\r\n".join(fold(l) for l in lines) + "\r\n").encode("utf-8"))
    return sum(1 for l in lines if l == "BEGIN:VEVENT")


counts = {s: build_ics(s) for s in SECTIONS}
print(f"wrote {PAGE.relative_to(ROOT)} and " +
      ", ".join(f"{ics_path(s).relative_to(ROOT)} ({n} events)" for s, n in counts.items()))
