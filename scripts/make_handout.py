"""Make a lab's Word handout and answer sheet from its lab page.

Run from the repository root:
  python3 scripts/make_handout.py chapters/<stem>-exercise.qmd exercises/<handout>.docx
Needs pandoc. The handout keeps the lab's text and turns the Questions
section into an answer sheet with a Name and Date line.
"""
import re, subprocess, sys, tempfile, os

src, out = sys.argv[1], sys.argv[2]
lines = []
for line in open(src, encoding="utf-8"):
    if line.startswith(":::"):
        continue
    line = line.replace(" {.unnumbered}", "")
    line = re.sub(r"\[([^\]]+)\]\((?:\.\./)[^)]*\)", r"\1", line)   # relative links -> text
    line = re.sub(r"\[([^\]]+)\]\((?!http)[^)]*\.qmd\)", r"\1", line)
    if line.strip() == "#### Questions":
        line = "# Answer sheet\n\nName: ______________________________    Date: ______________\n"
    lines.append(line)
with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
    f.write("".join(lines))
    tmp = f.name
subprocess.run(["pandoc", tmp, "-f", "markdown", "-o", out], check=True)
os.remove(tmp)
print("wrote", out)
