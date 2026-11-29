# Accessibility audit: Principles of GIS (geog491.org)

**Date:** 2026-11-29
**Standard:** WCAG 2.2, Level AA
**Commit audited:** `c1cb198` (main)

## Summary

The book is in good shape. The writing side is strong: every figure has a
detailed, useful `fig-alt`, headings are in order, every page has
`lang="en"` and a meaningful title, there is a working skip link, focus is
visible everywhere, and the reading settings menu (fonts including
OpenDyslexic, text size) is a real accessibility feature.

The problems are concentrated in the interactive parts:

1. **Chapter quiz** (`assets/quiz/quiz.js`, `quiz.css`): the order (tile)
   questions lose keyboard focus, the answer buttons claim to be radio
   buttons but don't act like them, the red/green feedback colors fail
   contrast, and screen readers may not hear the result.
2. **"Check your understanding" questions** (webexercises, in the chapter):
   the 7 dropdowns and 1 text box have no label.
3. **Glossary terms** are a separate Tab stop every time a term appears
   (77 on chapter 1).
4. A few **small contrast and target-size misses** that come from the theme.

## Status

All High and Medium findings are fixed (2026-11-29). After the fixes, axe
reports no High or Medium issues on any page; only the Low items L1 to L3
remain. What changed:

| Finding | Fix |
|---|---|
| H1 tile focus | `quiz.js`: the tile keeps focus after it moves, and the move is announced ("Measurement added, position 2. Your answer: ...") |
| H2 radio roles | `quiz.js`: answers are toggle buttons with `aria-pressed` in a `role="group"` (CSS selector updated to match) |
| H3 unlabeled self-check controls | `include/webex.js`: every dropdown and text box gets its question as an `aria-label` ("Question 1: Who coined ..."), automatically, so future chapters are covered too. Right/wrong is also announced and given hidden text next to the icon |
| H4 quiz colors | `quiz.css`: darker text greens/reds (5.3:1 to 6.5:1) and button backgrounds (5.2:1 and 5.6:1); bright colors kept for borders |
| M1 result not announced | `quiz.js`: one persistent live region after the quiz; the result is written into it after each answer |
| M2 answers not tied to question | `quiz.js`: answer group, text box and tile bank use `aria-labelledby` pointing at the question |
| M3 glossary Tab stops | `glossary.lua`: only a term's first use on the page is focusable (chapter 1: 77 to 19); later uses still pop up on hover and tap |
| M4 score label | `quiz.js`: visually hidden "Score 300" text instead of `aria-label` on a `div` |
| M5 reflow | `unc-colors.scss`: tables scroll inside their own box; long links wrap; self-check dropdowns shrink to fit. The page now fits 320 px. The table's empty header cell is now "Aspect" |
| M6 number keys | `quiz.js`: shortcuts only work while focus is inside the quiz |

The original findings are kept below for reference.

| Severity | Count |
|---|---|
| High (blocks or seriously hinders some users) | 4 |
| Medium | 6 |
| Low | 6 |

## How it was tested

- Rendered the site locally with Quarto 1.11.9, both the default (ungated)
  profile and the `geog491` profile (sign-in gate, PWA, polls, questions).
- Ran [axe-core](https://github.com/dequelabs/axe-core) 4.10 in Chromium
  (Playwright) on all 12 pages, with the WCAG 2.0/2.1/2.2 A and AA rules and
  best practices, in light and dark system color schemes (the site has no
  dark theme, so results were the same).
- Played through a full chapter quiz by keyboard (fill-in, order, multiple
  choice, true/false), running axe after each step.
- Opened the reading settings menu and a glossary popup and re-ran axe.
- Tabbed through a chapter page and checked focus visibility.
- Checked reflow at 320 px wide (WCAG 1.4.10).
- Ran axe on the sign-in screen, the offline page, and the admin page.
- Read the source of the sign-in gate, "Ask about this" questions, polls,
  and notifications dialogs. These need a signed-in student, so they were
  reviewed in code, not used live.

Automated tools find roughly a third of real-world issues. A short pass
with a screen reader (VoiceOver on a Mac or iPhone, or NVDA on Windows) on
the quiz page is still worth doing after fixes.

## Findings

### High

#### H1. Quiz order questions: keyboard focus is lost after every tile
**WCAG 2.4.3 Focus Order, 2.1.1 Keyboard** · `assets/quiz/quiz.js`, `renderOrder()`

Pressing Enter or Space on a tile moves it between the tile bank and the
answer line with `appendChild`. Moving the focused element out of the DOM
drops focus to `<body>` (confirmed in Chromium). A keyboard user has to
Tab from the top of the page back to the quiz after every single tile, and
a screen reader user is left with no idea where they are.

*Fix:* after moving the tile, call `t.focus()` on it (or on the next tile
in the bank). Also announce the move, e.g. with a small `aria-live`
region: "Measurement added, position 2 of 4."

#### H2. Quiz multiple-choice: radio roles without radio behavior
**WCAG 4.1.2 Name, Role, Value** · `renderChoice()`

The answers are `<button role="radio">` in a `role="radiogroup"`, so
screen readers announce "radio button, 1 of 4." But every answer is its
own Tab stop and the arrow keys do nothing, which is not how radio buttons
work, so users expecting arrows get stuck. Also, picking an answer is
announced only as "checked" with no other cue.

*Fix (simplest):* drop `role="radio"` / `role="radiogroup"` and use
`aria-pressed="true|false"` on plain buttons (a toggle-button group), which
matches how they behave now. Or keep the radio roles and add roving
`tabindex` plus Arrow key handling.

#### H3. "Check your understanding" dropdowns and text box have no labels
**WCAG 1.3.1 Info and Relationships, 4.1.2, 3.3.2 Labels** · `chapters/giscience-foundations.qmd` (section 1.6), webexercises

The 7 `<select class="webex-select">` and the one
`<input class="webex-solveme">` have no accessible name (axe: critical).
A screen reader says only "combo box" or "edit text", with no question.
Also, the correct/incorrect state after "Show Answers" is never announced.

*Fix:* give each control an `aria-label` that repeats or summarizes the
question, e.g. `<select class='webex-select' aria-label='Question 1 answer'>`,
or better, wrap each question's text in an element with an `id` and point
`aria-labelledby` at it. Add this to `_templates/chapter.qmd` so later
chapters get it automatically.

#### H4. Quiz feedback colors fail contrast
**WCAG 1.4.3 Contrast (Minimum), 1.4.11 Non-text Contrast** · `assets/quiz/quiz.css`

| Element | Colors | Ratio | Needed |
|---|---|---|---|
| "Continue" button (wrong answer) | white on `#ff4b4b` | 3.3 | 4.5 |
| Points, wrong answer ("−100 points") | `#ea2b2b` on `#ffdfe0` | 3.5 | 4.5 |
| "Correct!" title | `#58a700` on `#d7ffb8` | 2.7 | 3.0 (large) |
| Points, right answer | `#58a700` on `#d7ffb8` | 2.7 | 4.5 |
| Coach speech bubble ("Almost!") | `#f69393` on `#ffeded` | 2.0 | 3.0 |
| Coach speech bubble (right) | `#a1da6a` on `#e8ffd6` | 1.5 | 3.0 |

*Fix:* darken the text colors (for example a green near `#2f6b00` and a
red near `#b3261e` pass on those backgrounds), and darken the red button
to about `#c62828`. The "Not quite" title itself passes as large text.

### Medium

#### M1. Quiz result may not be read aloud
**WCAG 4.1.3 Status Messages** · `grade()`

The feedback sheet is created with `role="status"` and its text already
inside, then inserted. Many screen readers only announce changes to a live
region that already exists on the page, so "Not quite. Correct answer:
near" can be skipped; focus then lands on "Continue" with no context.

*Fix:* keep one empty `role="status"` element in the quiz at all times and
set its text after grading, or move focus to the sheet (give it
`tabindex="-1"`) instead of the Continue button.

#### M2. Quiz answers aren't tied to the question
**WCAG 1.3.1, 2.4.6 Headings and Labels** · `showQuestion()`, `renderChoice()`, `renderFill()`

When a new question loads, focus goes straight to the first answer, whose
group is labeled only "Answers" (fill-in: "Your answer"). A screen reader
user never hears the question unless they go looking for it.

*Fix:* give the prompt `<h2>` an `id` and use `aria-labelledby` on the
radiogroup / input / tile bank, or move focus to the prompt heading
(`tabindex="-1"`) when a question loads.

#### M3. Glossary terms are a Tab stop at every occurrence
**WCAG 2.4.3 (usability), 2.1.1** · `filters/glossary/glossary.lua`

Chapter 1 has 77 focusable glossary terms ("field" alone 8 times). A
keyboard user must Tab through all of them to reach the quiz link or the
next page. Otherwise the glossary is well built: `role="button"`,
`aria-describedby` to the definition, Escape closes, focus outline shows.

*Fix:* make only the first occurrence of each term per page (or per
section) focusable and popup-enabled, and leave later ones as plain text.

#### M4. Quiz score uses `aria-label` on a plain `<div>`
**WCAG 4.1.2** · `progressBar()`, `.sds-q-score`

`aria-label` is not allowed on a `<div>` with no role (axe: serious), so
the label is ignored and the visible score is `aria-hidden`. Screen reader
users get no score at all.

*Fix:* replace the `aria-label` with visually hidden text inside the div
(`<span class="visually-hidden">Score 300</span>`), or add `role="img"`.

#### M5. A chapter table forces horizontal scrolling on phones
**WCAG 1.4.10 Reflow** · `chapters/giscience-foundations.qmd`, `#tbl-systems-science`

At 320 px wide the whole page scrolls sideways to 424 px. (A closer look
during the fixes found three causes: this table, a long bare URL in
Further reading, and the widest self-check dropdown.) The table also has
an empty first header cell (axe: empty-table-header).

*Fix:* wrap wide tables in a scroll container (a small CSS rule such as
`.quarto-float-tbl > div { overflow-x: auto; }` in `assets/`), and put a
header in the first column ("Aspect" or similar) in the Markdown table.

#### M6. Quiz number-key shortcuts are always on
**WCAG 2.1.4 Character Key Shortcuts** · `renderChoice()`

While a choice question is showing, pressing 1-4 anywhere on the page
picks an answer (the listener is on `document`). Speech-input users and
anyone typing into, say, the search box's popup can trigger it by
accident. WCAG requires single-key shortcuts to be turnable off, or active
only when the component has focus.

*Fix:* attach the listener to the quiz card instead of `document`, so it
only works while focus is inside the quiz.

### Low

#### L1. Breadcrumb links: contrast 4.31:1
**WCAG 1.4.3** · Sandstone theme

The breadcrumb links (`#6c757d` on `#f8f5f0`, above each page title)
are just under 4.5:1. *Fix:* set `$breadcrumb-active-color` /
`$breadcrumb-color`, or the link color for `.quarto-title-breadcrumbs`, to
something darker in `assets/unc-colors.scss`.

#### L2. "Did you know?" callout title: contrast 4.33:1
**WCAG 1.4.3** · `assets/unc-colors.scss`, `.callout.did-you-know`

Mountain Dusk text on the 60% Coastal Sand panel is just under 4.5:1.
*Fix:* make the panel lighter (for example `rgba($unc-coastal-sand, 0.4)`)
or darken the title color a step.

#### L3. Sidebar collapse arrows are small
**WCAG 2.5.8 Target Size (Minimum)** · Quarto sidebar

The arrow that collapses "Unit 1" is 20 × 18 px (24 × 24 required unless
spaced). *Fix:* `.sidebar-item-toggle { min-width: 24px; min-height: 24px; }`.

#### L4. Welcome page has two `<h1>`s
**Best practice** · `index.qmd`

The page has "Principles of GIS" (the book title) and "Welcome" both as
`h1`. Not a failure, but screen reader users navigating by heading get two
top levels. This comes from Quarto's book index; leaving it is fine.

#### L5. Admin page has no `<main>` landmark
**Best practice** · `admin/index.html`

The sign-in card and dashboard aren't inside `<main>`. Instructor-only, so
low impact. *Fix:* wrap the page body content in `<main>`.

#### L6. The PDF textbook is not tagged
**WCAG 1.3.1 (for PDFs), PDF/UA**

The PrettyPDF build doesn't request a tagged PDF, so screen readers read
the PDF as an unstructured stream and the figures have no alt text there.
The HTML book is the accessible version, which is fine, but it is worth
saying so on the Download PDF link or in the syllabus. Recent Quarto and
LaTeX releases can produce tagged PDFs (`pdf-standard: ua-2` with LuaLaTeX);
worth testing later, as it may need changes to the PrettyPDF template.

## What already works well

- **Alt text:** every figure has detailed `fig-alt` that describes axes,
  ranges, and the pattern, separate from the caption. The cover, author
  photo, and Rastie images also have good alt text.
- **Structure:** one topic per heading, no skipped levels in chapters,
  numbered sections, `lang="en"` on every page including the offline page
  and admin page, descriptive page titles.
- **Keyboard:** skip link, logical Tab order, visible focus outline on
  every control tested (2-3 px).
- **Reading settings menu:** proper button with `aria-expanded` /
  `aria-controls`, fieldsets with legends, Escape closes and returns focus,
  text size announced via `aria-live`.
- **Sign-in screen:** labeled email and code fields with
  `autocomplete="email"` / `one-time-code`, a `role="status"` message,
  dialog with a heading as its label; content behind it is not reachable.
- **Dialogs** (Ask about this, My questions, Polls, Notifications) use the
  native `<dialog>` with `showModal()`, so focus is trapped and Escape
  works; titles are linked with `aria-labelledby`. The "Ask about this"
  button also responds to keyboard text selection (`keyup`).
- **Motion:** the quiz respects `prefers-reduced-motion` (confetti and pop
  animations off), and quiz sounds have an on/off button with
  `aria-pressed`.
- **Reflow:** apart from the one table (M5), pages fit 320 px with no
  sideways scrolling.

## Not covered

- Live use of the signed-in features (questions, polls, notifications,
  the admin dashboard) with a screen reader.
- Real assistive technology testing (VoiceOver, NVDA, JAWS, Dragon).
- Video or audio (the book has none yet). When added, they need captions
  (1.2.2) and, for video with important visuals, audio description (1.2.5).
- Future chapters. Re-run this audit after new chapters are added; the
  per-chapter risks are missing `fig-alt`, unlabeled webexercises
  controls (H3), and wide tables (M5).
