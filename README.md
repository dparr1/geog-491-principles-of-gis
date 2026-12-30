# Principles of GIS (GEOG 491)

A working-draft textbook for **GEOG 491, Principles of GIS**, at UNC-Chapel Hill, written by David
Parr from the course lectures. It is a [Quarto](https://quarto.org) book, set up the same way as the
[GEOG 215](https://github.com/dparr1/geog-215-spatial-data-science) and
[GEOG 370](https://github.com/dparr1/geog-370-geographic-information-science) textbooks: the same
sign-in, progress tracking, quizzes, questions, polls, glossary, references, admin page and
home-screen app. It was copied from the GEOG 370 repo, which has no R, so this book has no R either.

The book is published in two places from this repo:

| Site | Who can read it | Built by |
|---|---|---|
| **https://geog491.org** | Students on the class roster, after signing in with an emailed code. Their progress is recorded for the instructor. | Cloudflare Workers Builds (`wrangler.jsonc`, `scripts/cloudflare-build.sh`) |
| **https://daveparr.com/principles-of-gis/** | Anyone. No sign-in, and nothing is recorded. | GitHub Action (`.github/workflows/publish.yml`), which commits the rendered book into the `daveparr.com` repo once the `DAVEPARR_DEPLOY_KEY` secret is set |

Both rebuild automatically on every push to `main`. **Neither is live yet**: see
[Setting up geog491.org](#setting-up-geog491org) below.

## Setting up geog491.org

Everything in the repo is ready; these are the one-time steps outside it.

### 1. Cloudflare (hosting)

1. **Add the domain.** If geog491.org isn't already on Cloudflare, add it (Websites ▸ Add a domain)
   and point the registrar's nameservers at Cloudflare.
2. **Create the Worker from this repo.** Workers & Pages ▸ Create ▸ Import a repository ▸
   `dparr1/geog-491-principles-of-gis`. Keep the Worker name `geog-491-principles-of-gis` (it must
   match `name` in `wrangler.jsonc`), production branch `main`, and the deploy command
   `npx wrangler deploy`. Leave the build command empty: `wrangler deploy` runs
   `scripts/cloudflare-build.sh` itself (it installs Quarto, renders the gated book with the
   `geog491` profile, and copies in the admin page and app files).
3. **Attach the domain.** Worker ▸ Settings ▸ Domains & Routes ▸ Add ▸ Custom domain ▸
   `geog491.org` (and `www.geog491.org` if you want it).

Cloudflare then builds a preview for every branch, and merging into `main` publishes geog491.org.

### 2. Supabase (sign-in and progress)

geog491.org shares the **existing** Supabase project with geog215.org and geog370.org, filed under
course code `geog491`. No new project is needed. In that project:

1. **SQL Editor:** add the course and the address that question emails go to:
   ```sql
   insert into public.courses (course, title, site_url)
   values ('geog491', 'GEOG 491: Principles of GIS', 'https://geog491.org')
   on conflict (course) do nothing;
   update public.courses set questions_email = 'daveparr@unc.edu' where course = 'geog491';
   ```
2. **Authentication ▸ URL Configuration ▸ Redirect URLs:** add `https://geog491.org/**`. Without it,
   the emailed sign-in link won't bring students back to geog491.org (the 6-digit code still works).
3. **Email templates:** if they still say "GEOG 215," reword them as described for GEOG 370, since
   one template serves every course.
4. **Students:** at https://geog491.org/admin/ (or either other admin page), pick **GEOG 491** in the
   Course picker, then **Add students**. An instructor with an empty `courses` list already sees
   GEOG 491; a GEOG 491-only TA is
   `insert into public.instructors (email, courses) values ('ta@unc.edu', '{geog491}');`

Details, and how to test the sign-in, are in `supabase/README.md`.

### 3. Resend (email)

Nothing to do. Sign-in and question emails go out from `mail.geog215.org`, the same as for GEOG 370
(Supabase has one SMTP sender per project).

### 4. GitHub (public copy and PDF)

- **daveparr.com copy:** add a deploy key with write access to the `daveparr.com` repo (its Settings ▸
  Deploy keys) and save the private half as this repo's `DAVEPARR_DEPLOY_KEY` Actions secret. Until
  then the Action still renders the book and PDF but skips publishing to daveparr.com.
- **PDF:** the Action publishes the PDF to this repo's `textbook-pdf` release on every push to
  `main`, and the books' "Download PDF" links point there:
  https://github.com/dparr1/geog-491-principles-of-gis/releases/download/textbook-pdf/Principles-of-GIS.pdf

### 5. Optional: Google Analytics

Create a GA4 property for geog491.org, then uncomment `google-analytics` in `_quarto-geog491.yml`
with its measurement ID, and add the Google Analytics row back in `privacy.qmd`. Don't reuse
GEOG 215's ID.

## Site layout

Every page has a top menu: **Welcome**, **Syllabus**, **Schedule**, **Checklist**, and **Textbook**
(highlighted by `assets/navbar-active.html`), the same layout as geog370.org and geog215.org. The
left sidebar has two sections, *Course* and *Textbook*: Quarto books can't nest parts, so
`assets/sidebar-textbook.html` moves the Preface, units, and appendices under a *Textbook* heading
when the page loads (full site only). The course pages are in the same order as on geog370.org.

| Page | File | Sign-in on geog491.org |
|---|---|---|
| Welcome (home page) | `index.qmd` | Public |
| Start Here: welcome, principles, quads, and AI videos | `start-here.qmd` | Public |
| Syllabus (units and modules, class meetings, objectives, grade bundles, AI rules) | `syllabus.qmd` | Public |
| How Grading Works: marks, revising, tokens, late work, grading videos | `grading.qmd` | Public |
| Schedule (week by week) | `schedule.qmd` | Public |
| Semester Checklist (tick boxes saved in the browser; `assets/checklist.js`) | `checklist.qmd` | Public |
| Office Hours: course staff and office hours (old `materials.html` redirects here) | `office-hours.qmd` | Students only |
| Policies: course and University policies | `policies.qmd` | Public |
| AI policy (linked from the syllabus) | `ai-policy.qmd` | Public |
| Student services (linked from the syllabus) | `student-services.qmd` | Public |
| Learning Experiments Guide: 4-week study experiments and the design card (share days to be announced) | `learning-experiments.qmd` | Public |
| Quad Handbook: support roles, feedback, presentations | `quad-handbook.qmd` | Public |
| Privacy policy (linked from the sign-in screen and page footer) | `privacy.qmd` | Public |
| About | `about.qmd` | Public |
| Textbook: preface, units, chapters, chapter quizzes, glossary, references | `preface.qmd`, `units/`, `chapters/`, `glossary.qmd`, `references.qmd` | Students only |

The grade bundles table is in `_grade-bundles.qmd`, which the Syllabus and How Grading Works pages
both include. The "Version / Beta (testing)" note under each page title on geog491.org is
`assets/version-note.html`: change `VERSION_DATE` there when the site changes.

The public pages are listed in `PUBLIC_PAGES` in `assets/auth-gate.html`; keep that list in step
with the menu in `_quarto-site.yml`.

The Welcome, Syllabus, Schedule, Checklist and Office Hours pages are **drafts** (each has a
`TO FILL IN` or `SCAFFOLD` comment): meeting times, office hours, grading, the schedule and
deadlines say "to be announced." `schedule.qmd` and `checklist.qmd` only list the Spring 2027 UNC
calendar weeks and holidays so far. Once GEOG 491's semester plan is set, GEOG 370's
`scripts/make-schedule.py` and `scripts/make-checklist.py` can be ported to generate both pages
(plus a subscribable calendar and PDF/Word checklist downloads) from one JSON file.

**Embedding pages in Canvas.** Add `?embed=1` to any page's address and it shows only the page
itself, with no top menu, sidebar, table of contents or footer (`assets/embed.html`, the same file
as GEOG 215's and GEOG 370's). Links to other book pages keep `?embed=1`, links to other sites
open in a new tab, and an "Open in new tab" button gives the full page. Inside a frame the sign-in
gate asks for the emailed code.

The public pages are listed in `PUBLIC_PAGES` in `assets/auth-gate.html`; keep that list in step with
the menu in `_quarto-site.yml`.

daveparr.com/principles-of-gis/ and the PDF textbook get **only the textbook**: the unit pages,
chapters, glossary and references, with the Preface as the first page, no top menu, and **no
quizzes** (those are only on geog491.org). Links to quiz pages on the unit pages and in the Preface
are wrapped in `::: {.content-hidden when-profile="textbook"}`. The `textbook` profile
(`_quarto-textbook.yml`) lists those chapters, and `_quarto-site.yml` lists the full site; one of the
two is always active, and `site` is the default. A new chapter goes in both files.

## What's in the book

The book has **20 chapters in seven units**. Each chapter `chapters/<slug>.qmd` has a graded lab
(`<slug>-exercise.qmd`, with a Word handout in `exercises/`), a quiz page (`<slug>-quiz.qmd`) and a
question bank (`quizzes/<slug>.json`). Some chapters also have optional extra labs
(`<slug>-extra-<name>.qmd`). Each unit has a page (`units/unit-<n>.qmd`) and a unit quiz
(`units/unit-<n>-quiz.qmd`, with `quizzes/unit-<n>.json` listing the unit's chapter banks). Every
chapter's figures are drawn by a script in `scripts/figures/`.

| Unit | Chapter (slug) | Quiz bank | Extra labs |
|:--|:--|:--|:--|
| 1. Foundations, coordinates, and data models (`units/unit-1.qmd`) | 1. Foundations: Geographic Information Science (`giscience-foundations`) | `quizzes/giscience-foundations.json` (42 questions) |  |
|  | 2. Coordinate Systems, Projections, and Geodesy (`geodesy-datums-projections`) | `quizzes/geodesy-datums-projections.json` (48 questions) |  |
|  | 3. Data Models and Data Structures (`data-models-topology`) | `quizzes/data-models-topology.json` (50 questions) |  |
| 2. Spatial databases and data acquisition (`units/unit-2.qmd`) | 4. Spatial Databases and Data Management (`geodatabases-sql`) | `quizzes/geodatabases-sql.json` (50 questions) |  |
|  | 5. Data Acquisition and Creation (`data-acquisition`) | `quizzes/data-acquisition.json` (43 questions) | `data-acquisition-extra-data-inventory`, `data-acquisition-extra-osm-accuracy` |
| 3. Vector, raster, and cost distance analysis (`units/unit-3.qmd`) | 6. Vector Analysis (`vector-analysis`) | `quizzes/vector-analysis.json` (45 questions) |  |
|  | 7. Raster Analysis and Map Algebra (`raster-analysis`) | `quizzes/raster-analysis.json` (48 questions) |  |
|  | 8. Cost Distance Modeling (`cost-distance`) | `quizzes/cost-distance.json` (45 questions) |  |
| 4. Surfaces: terrain, 3D, and interpolation (`units/unit-4.qmd`) | 9. Terrain and Surface Analysis (`terrain-analysis`) | `quizzes/terrain-analysis.json` (49 questions) | `terrain-analysis-extra-viewshed` |
|  | 10. 3D Modeling and Visualization (`modeling-3d`) | `quizzes/modeling-3d.json` (45 questions) |  |
|  | 11. Spatial Interpolation and Geostatistics (`interpolation`) | `quizzes/interpolation.json` (50 questions) |  |
| 5. Spatial statistics and networks (`units/unit-5.qmd`) | 12. Spatial Statistics and Pattern Analysis (`spatial-statistics`) | `quizzes/spatial-statistics.json` (59 questions) | `spatial-statistics-extra-maup`, `spatial-statistics-extra-morans-i`, `spatial-statistics-extra-point-patterns`, `spatial-statistics-extra-regression` |
|  | 13. Network Analysis and Accessibility (`network-analysis`) | `quizzes/network-analysis.json` (50 questions) |  |
| 6. Modeling processes and remote sensing (`units/unit-6.qmd`) | 14. Spatial Diffusion and Spread Modeling (`spatial-diffusion`) | `quizzes/spatial-diffusion.json` (45 questions) |  |
|  | 15. Agent-Based Modeling (`agent-based-modeling`) | `quizzes/agent-based-modeling.json` (45 questions) |  |
|  | 16. Remote Sensing Integration (`remote-sensing`) | `quizzes/remote-sensing.json` (50 questions) |  |
| 7. Automation, communication, and ethics (`units/unit-7.qmd`) | 17. Automation, Scripting, and Reproducible GIS (`automation-reproducibility`) | `quizzes/automation-reproducibility.json` (55 questions) | `automation-reproducibility-extra-modelbuilder` |
|  | 18. Cartography and Geovisualization: Beyond the Basics (`cartography`) | `quizzes/cartography.json` (45 questions) |  |
|  | 19. Web GIS, Cloud, and Emerging Technologies (`web-gis`) | `quizzes/web-gis.json` (49 questions) | `web-gis-extra-building-model` |
|  | 20. Ethics, Privacy, and Critical GIS (`ethics-geoai`) | `quizzes/ethics-geoai.json` (45 questions) |  |

That is 20 chapters, 958 quiz questions and 9 extra labs. The book uses ArcGIS Pro for
analysis and ArcGIS Online for sharing (hosted layers, web maps and scenes, field apps, StoryMaps,
dashboards and online notebooks). The full list of candidate topics is in the course's topic brainstorm,
which also names the cross-cutting threads (uncertainty, scale and the MAUP, local North Carolina
data, and reproducibility) that the Preface describes.

To add more:

1. **A unit:** copy `_templates/unit.qmd` to `units/unit-<n>.qmd` and add it as a `part` in both
   `_quarto-site.yml` and `_quarto-textbook.yml`.
2. **A chapter:** copy `_templates/chapter.qmd` to `chapters/<chapter>.qmd` and list it under its unit
   in both files. Describe the unit in the Preface's *How this book is organized*, and link the chapter
   from the *Units and modules* table in `syllabus.qmd`.
3. **Its quiz:** copy `_templates/chapter-quiz.qmd` to `chapters/<chapter>-quiz.qmd` (listed right
   after the chapter, in `_quarto-site.yml` only) and write `quizzes/<chapter>.json` from
   `_templates/quiz-bank.json`. Add the bank's `id` to `BOOK_ORDER` in `admin/index.html`. See
   `quizzes/README.md`.
4. **A unit quiz:** `_templates/unit-quiz.qmd` and a `quizzes/unit-<n>.json` that lists the unit's
   chapter banks.
5. **Key terms:** add them to `glossary.yml`. They get hover definitions in the chapters and appear on
   the Glossary page.
6. **References:** add BibTeX entries to `references.bib` and cite them as `[@key]`. Every cited work
   appears once, on the References page at the end of the book (`chapters/_metadata.yml` turns off the
   per-chapter lists).

Readers get:

- **Hover definitions for key terms** from `glossary.yml` (`filters/glossary/`).
- **Duolingo-style chapter quizzes** (`assets/quiz/`): multiple choice, true/false, fill in the
  blank, and put-the-tiles-in-order questions, with the instructor cartoon, sounds, scores and the
  weekly leaderboard.
- **Self-check questions** inside chapters, written as plain HTML that uses the
  [webexercises](https://psyteachr.github.io/webexercises/) CSS and JS in `include/` (no R needed).
- **Ask a question** on highlighted text, **polls and surveys**, **announcements** (push
  notifications), and a reading settings menu ("Aa").

## How the site works

- **Rendering.** `_quarto.yml` defines the book. There is no executable code, so Quarto alone renders
  it, locally, in the GitHub Action, and on Cloudflare.
- **geog491.org profile.** `quarto render --profile geog491` (`_quarto-geog491.yml`) adds the sign-in
  gate (`assets/auth-gate.html`), the app files, questions, polls and notifications.
- **Sign-in and progress.** The same [Supabase](https://supabase.com) project as geog215.org holds
  the roster and progress; every row is filed under course `geog491`. Students type their email and
  receive a one-time code or link, sent through Resend from `mail.geog215.org`. Only GEOG 491 roster
  and instructor emails can sign in.
- **Admin page.** https://geog491.org/admin/ (`admin/index.html`) is the same admin page as
  geog215.org/admin/; pick GEOG 491 in its Course picker. It is copied only into the geog491.org
  build, never the public copy.
- **Home-screen app.** geog491.org can be added to a phone's home screen, where it opens full screen
  with its own icon (the cover's dragon with a Mountain Dusk "491" band). `pwa/` holds the manifest, icons,
  iPhone/iPad loading screens (made from `images/cover.jpg`), an offline page, and a service worker
  that saves pages a student has opened so they load offline. Supabase requests and `/admin/` are
  never cached. `assets/pwa-head.html` links them in (geog491 profile only), and the Cloudflare build
  copies them to the site root. After changing the cover, rerun `python3 scripts/make-splash.py` and
  `python3 scripts/make-icons.py path/to/AtkinsonHyperlegibleNext-ExtraBold.ttf`.
- **Colors.** UNC Mountain Dusk, with Ginkgo and Carolina Blue accents (`assets/unc-colors.scss`), so the
  site looks different from GEOG 215 (Bolin Creek) and GEOG 370 (Piedmont Pine).

## Repository layout

| Path | Contents |
|---|---|
| `index.qmd`, `syllabus.qmd`, `schedule.qmd`, `checklist.qmd`, `office-hours.qmd`, `policies.qmd`, `ai-policy.qmd`, `student-services.qmd`, `privacy.qmd`, `about.qmd` | Course pages |
| `preface.qmd` | Textbook preface |
| `units/`, `chapters/` | Unit pages, and one `.qmd` per chapter plus its `-quiz.qmd` page |
| `_templates/` | Templates for a unit, chapter, chapter quiz, unit quiz and quiz bank (never rendered) |
| `quizzes/` | Chapter quiz question banks (JSON) and how to write them |
| `assets/quiz/` | The quiz engine (`quiz.js`, `quiz.css`), including the instructor cartoon and the happy and sad dragon reactions (`img/`) |
| `assets/auth-gate.html` | The geog491.org sign-in screen and progress tracking |
| `admin/` | The instructor admin page |
| `supabase/` | How geog491.org uses the shared Supabase database |
| `images/` | The cover and figures |
| `glossary.yml`, `glossary.qmd` | Key terms and definitions, and the Glossary page built from them |
| `references.bib`, `references.qmd` | Cited works, and the References page built from them |
| `filters/glossary/` | Lua filter, script, and styles for the hover definitions |
| `include/` | webexercises CSS and JS |
| `_extensions/` | Quarto extension for the PDF (PrettyPDF), with this book's heading styles |
| `assets/pdf-*.tex`, `filters/pdf-characters.lua` | PDF cover, front pages, and font fallbacks |
| `scripts/cloudflare-build.sh` | Cloudflare build: installs Quarto and renders the gated book |
| `scripts/figures/` | Python scripts that draw the chapters' figures |
| `pwa/`, `assets/pwa-head.html`, `scripts/make-icons.py`, `scripts/make-splash.py` | The home-screen app: manifest, icons, loading screens, offline page and service worker |

## Working on the book

```sh
quarto preview                      # full site without the sign-in gate, live reload
quarto render --profile geog491     # geog491.org version, with the sign-in gate
quarto preview --profile textbook   # daveparr.com version: textbook only, no quizzes (the
                                    # Action also copies preface.qmd over index.qmd first)
quarto render --to PrettyPDF-pdf --profile textbook   # the PDF textbook, no quizzes
```

The PDF needs a LaTeX install (TinyTeX: `quarto install tinytex`). Its cover is `images/cover.jpg`,
placed full-page by `assets/pdf-cover.tex`. The copyright, dedication, and table of contents pages
are in `assets/pdf-front-pages.tex`.

Changes go through a pull request into `main`; Cloudflare builds a preview of each branch, and
merging publishes both sites.

## History

**November 28, 2026: the site is set up.** The structure, styling, build and deploy setup, sign-in,
progress tracking, quizzes, questions, polls, glossary, references, admin page and home-screen app
are copied from the GEOG 370 textbook (itself built from GEOG 215's), with a Mountain Dusk
look and app icons made from the new cover. Chapter 1, *Foundations of Geographic Information
Science*, is added as a sample with its chapter quiz, glossary terms and references. The Welcome,
Syllabus and Course resources pages are drafts until the GEOG 491 syllabus is set.

**December 9, 2026: the book is reordered.** The 20 chapters are rearranged into seven units:
foundations, coordinates and data models; spatial databases and data acquisition; vector, raster and
cost distance analysis; surfaces; spatial statistics and networks; modeling processes and remote
sensing; and automation, communication and ethics. Data quality and metadata are now part of
Chapter 4, rasters and terrain and hydrology are one chapter (9), the four spatial statistics chapters
are one (12), suitability is part of raster analysis (7), and reproducible workflows and Python are
one chapter (17). New chapters cover vector analysis, cost distance, 3D modeling, spatial diffusion,
agent-based modeling and cartography. The old chapters `suitability`, `rasters-terrain`, `hydrology`,
`spatial-autocorrelation`, `hot-spot-analysis`, `point-patterns`, `spatial-regression`,
`reproducible-workflows`, `python-arcpy` and `data-quality-metadata` were deleted; some of their labs
live on as extra labs. The unit pages, unit quizzes, Preface and Capstone Project Guide follow the
new order.
