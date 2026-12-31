# geog491.org sign-in, progress, questions and polls

geog491.org uses **the same Supabase project, Resend domain and database as
geog215.org**. The database was built for several classes ("Adding another
class" in the GEOG 215 repo's `supabase/README.md`): every roster row and
every progress row has a **course** and a **term**, and this site sends the
course code `geog491` (`SDS_COURSE` in `assets/auth-gate.html`), so GEOG 491
students only get into GEOG 491 and everything they do is filed under it.

**The database's source of truth is the GEOG 215 repo**
([`supabase/setup.sql`](https://github.com/dparr1/geog-215-spatial-data-science/blob/main/supabase/setup.sql)
and its [`supabase/README.md`](https://github.com/dparr1/geog-215-spatial-data-science/blob/main/supabase/README.md),
which covers the admin page, polls, questions, limits and troubleshooting).
This repo deliberately has no copy of `setup.sql`, so there is never a second,
older version that could be run against the shared database by mistake.

The files here that talk to Supabase are copies of the GEOG 215 ones, with
the course code and names changed:

| File | What it is |
| --- | --- |
| `assets/auth-gate.html` | The sign-in screen on every gated geog491.org page (`SDS_COURSE = "geog491"`), including the class demo code (see [below](#class-demo-code-for-showing-the-book-in-class)). |
| `assets/questions.html` | "Ask a question" on highlighted text, and **My questions**. |
| `assets/polls.html` | Poll and survey banner, and the students' **Polls** list. |
| `assets/quiz/` | The chapter quiz engine (results go to `record_chapter_quiz_answer`; the weekly top-ten leaderboard after each quiz comes from `quiz_week_leaderboard`; the daily quiz streak shown after the first quiz of the day comes from `quiz_day_streak`, section 15 of the GEOG 215 `setup.sql`). |
| `assets/notifications.html` | The students' **Notifications** button (announcements as push notifications). |
| `assets/video-tracking.html` | Video viewing: for signed-in students, records which parts of each embedded YouTube video they played on the site (`record_video_watch`, section 13 of `setup.sql`). The admin page's **Videos** tab shows it per video and per student. See *Video viewing* in the GEOG 215 repo's `supabase/README.md`. |
| `assets/tutor.html` | **Ask Rastie**, the AI course tutor chat (see [Course tutor](#course-tutor)). |
| `scripts/build-tutor-index.py` | Splits this site's pages into passages and loads them into the tutor's search table as course `geog491` (run by `.github/workflows/tutor-index.yml`). |
| `assets/exercise-release.html` | Exercise release: every exercise page stays a **Coming soon** page for students (check Canvas for the data and details) until you release it on the admin page's **Exercises** tab; you always see the whole page with a banner. Uses section 17 of the GEOG 215 `setup.sql`; see *Exercise release* in the GEOG 215 repo's `supabase/README.md`. |
| `admin/live.html` and `live/index.html` | Live polls in class: you write and present them at https://geog491.org/admin/live.html (or **Live polls** on the admin page), and students answer on their phones at **geog491.org/live**. Uses section 18 of the GEOG 215 `setup.sql` (already run Dec 31 2026); see *Live polls (in class)* in the GEOG 215 repo's `supabase/README.md`. |
| `admin/index.html` | The admin page at https://geog491.org/admin/. It's the same page as geog215.org/admin/ (both show every course you teach); this copy shows GEOG 491's page titles and lists its quizzes in book order (`BOOK_ORDER`). It also has a **Weekly quizzes** tab (`admin_quiz_week`) that geog215.org/admin/ doesn't have yet. |
| `progress.qmd`, `assets/progress.js`, `assets/progress.css`, `assets/progress-read.html` | **My Progress** (top menu, behind sign-in): chapters read, quiz results, daily streak, badges, tokens and what's next from the Checklist. "Read" = reached the end of a chapter after time on the page (`record_page_read`). Section 19. On the admin page, the **Progress** button on a student's row opens their page. |
| `my-tokens.qmd` | **My Tokens**: the student's own token balance and history, once you choose **Students can see their balance** on the admin page's **Tokens** tab (enter or import balances there). Section 24. |
| `assets/badges.html`, `assets/badges/` | Rastie badges for milestones ("Badges" bottom-right, "New badge!" pop-up), admin **Badges** tab. Section 21. GEOG 491 has no R code, so it has no code badges; its "every chapter" badge needs 20 chapter quizzes and "Grand Tour" needs 7 unit quizzes (`sds_badge_counts` in `setup.sql`: change it there if quizzes are added or removed). |
| `puzzle.qmd`, `assets/puzzle/` | The **Daily Map Puzzle** (Course sidebar): name a place, name a projection, spot the map mistake; admin **Map puzzle** tab. Section 20. Its map-mistake explanations link to this textbook's chapters (`THEMATIC` and `CRS` in `puzzle.js`). Puzzle numbers and places are the same on all three sites. |
| `gallery.qmd`, `assets/gallery.js`, `assets/gallery.css`, `assets/gallery-link.html`, `admin/gallery.html` | The optional **Class map gallery**: off until you turn it on at https://geog491.org/admin/gallery.html (**Map gallery** on the admin page). Section 22. |
| Admin **Stuck points** tab | Heat map of where students get stuck, by chapter, and a list of what to reteach. Wrong quiz answers are saved by `assets/quiz/quiz.js` (`record_quiz_wrong_answer`, section 23). No code column here (GEOG 491 has no R code). |
| `chapters/projection-playground.qmd`, `assets/projection-playground/` | **Projection playground** after the Coordinate Systems, Projections, and Geodesy quiz: drag countries across 9 projections. No database. Site profile only (not in the PDF or on daveparr.com). |

All of these came from geog215.org (Dec 31 2026); details are in the GEOG 215
repo's `supabase/README.md`.

Announcements (push notifications) are sent from the admin page's
**Announcements** tab by the `push` Edge Function, which lives in the GEOG 215
repo (`supabase/functions/push/`) and serves both courses. Setup and
troubleshooting are in that repo's `supabase/README.md`, "Push notifications
(announcements)". Nothing extra is needed for GEOG 491 once it's set up
there: students tap **Notifications** (bottom right) on geog491.org, and
`pwa/sw.js` shows what you send.

If the database changes in the GEOG 215 repo (a new `record_*` or `admin_*`
function, say), copy the matching change to these files.

## One-time setup for GEOG 491

Nothing new is needed in Resend, and no new Supabase project. In the
**existing** Supabase project:

1. **Add the course** (SQL Editor):
   ```sql
   insert into public.courses (course, title, site_url)
   values ('geog491', 'GEOG 491: Principles of GIS', 'https://geog491.org')
   on conflict (course) do nothing;
   ```
2. **Questions email:**
   ```sql
   update public.courses set questions_email = 'daveparr@unc.edu' where course = 'geog491';
   ```
3. **Authentication > URL Configuration > Redirect URLs:** add
   `https://geog491.org/**` (and, for Cloudflare preview builds, the
   `*.workers.dev` preview address if you want emailed links to work there).
   Without it the emailed link won't bring students back to geog491.org; the
   code in the email works either way.
4. **Email template:** the sign-in email says "GEOG 215" (subject and body).
   Supabase has one template per project, so reword both templates
   (**Confirm signup** and **Magic Link**) to something general, such as
   "Your course textbook sign-in code" / "Sign in to your course textbook".
   This also changes what GEOG 215 students see. The sender name in **SMTP
   Settings** (`GEOG 215`) is shared the same way; consider
   `Dr. Parr's textbooks` or similar.
5. **Instructors:** an instructor whose `courses` is empty already sees every
   course, GEOG 491 included. For a GEOG 491 TA only:
   ```sql
   insert into public.instructors (email, courses) values ('ta@unc.edu', '{geog491}');
   ```
6. **Add students** at https://geog491.org/admin/ (or geog215.org/admin/):
   pick **GEOG 491** in the Course picker, then **Add students** with the term.

### Test it

Add a test student with an address you can read, open https://geog491.org in
a private window, and sign in once with the code and once with the link. The
visit should appear on the admin page's **Activity** tab under GEOG 491 and
not under GEOG 215. Delete the test student afterwards.

## Course tutor

**Ask Rastie** is the same AI tutor as geog215.org's (Claude Haiku 5.5),
answering from this site's pages. The `tutor` Edge Function, its rules
(`supabase/functions/tutor/prompt.ts`) and the database (section 16 of
`setup.sql`) live in the GEOG 215 repo and serve all three courses; see
*Course tutor* in that repo's `supabase/README.md`. It reads Dr. Parr's and
the TA's emails and office hours from this site's Office Hours page.

Setting it up for GEOG 491 (once):

1. **GitHub secret:** in this repo, **Settings > Secrets and variables >
   Actions > Repository secrets**, add `SUPABASE_SECRET_KEY` (the same
   `tutor-index` sb_secret_ key as the GEOG 215 repo).
2. **Load the pages:** run **Actions > Refresh the tutor's search index >
   Run workflow** once. After that it runs on every push to `main` that
   changes a page.
3. **Test:** as an instructor you always see **Ask Rastie**. The admin
   page's **Tutor** tab (with GEOG 491 picked) shows the passage count,
   on/off for students, the daily limit and every conversation.
4. **Privacy:** this repo's privacy page is version 1.2 with the tutor
   added; set **1.2** on the admin page's **Consent** tab for GEOG 491.

## Class demo code (for showing the book in class)

A shared code that lets anyone read the signed-in pages without an account,
so students who aren't on the roster yet can try the book in class.

**One-time setup:** run section 12 of GEOG 215's
[`supabase/setup.sql`](https://github.com/dparr1/geog-215-spatial-data-science/blob/main/supabase/setup.sql)
(`-- 12. Class demo`, down to `-- Everyday tasks`) in the SQL Editor, if it
hasn't been run already for geog215.org's demo: both sites use the same
`demo_access` table (one row per course) and functions. Until it has been run,
the admin tab says to run it and every demo code is refused.

**Turn it on:** https://geog491.org/admin/ > **Class demo** tab (with GEOG 491
picked). Type a code (6 to 32 letters, digits or dashes, such as `PINE491`;
leave it blank for a random one), choose when it should turn itself off (90 minutes,
3 hours, 24 hours, a week, or never), and click **Turn on**. The tab then
shows how many people have opened it, and the demo link, `https://geog491.org/#demo=PINE491`, with a **Copy**
button. Students either open that link, or go to geog491.org, open any
chapter and click **Have a class demo code?** on the sign-in screen.

**Turn it off:** **Turn off** on the same tab, or let it run out. Each
browser checks the code again on every page it opens, so demo readers are
locked out on their next page. Turning it on again with a different code
also locks out everyone using the old one.

What a demo reader can and can't do:

- They can read every chapter, exercise page and quiz, and answer the
  self-checks and quiz questions in the browser.
- It is not a Supabase account, so nothing is recorded (no page visits,
  self-checks or quiz answers), there's no weekly leaderboard for them and they
  never appear on anyone else's, and **Ask a question**, polls and
  notifications don't appear. The corner of the page says "Class demo:
  nothing is saved", with a **Leave demo** button.
- The admin page refuses them like any stranger. No
  roster names or emails ever reach their browser.

In SQL (SQL Editor), for when the admin page isn't handy:

```sql
-- on for 3 hours with the code PINE491
insert into public.demo_access (course, code, enabled, expires_at)
values ('geog491', 'PINE491', true, now() + interval '3 hours')
on conflict (course) do update
set code = excluded.code, enabled = true, expires_at = excluded.expires_at, updated_at = now();

-- off
update public.demo_access set enabled = false, updated_at = now() where course = 'geog491';
```

## Things that stay GEOG 215-branded

- Sign-in emails come from `login@mail.geog215.org`, and question emails from
  `questions@mail.geog215.org` (the "From" name uses the course title, so it
  reads "GEOG 491 Questions"). Sending from `mail.geog491.org` would need a
  new Resend domain and, for sign-in email, a different SMTP sender for the
  whole Supabase project, so it isn't worth changing.
- The questions email's "Answer on the admin page" link points to
  geog215.org/admin/, which works for every course.
