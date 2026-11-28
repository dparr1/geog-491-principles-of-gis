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
| `assets/auth-gate.html` | The sign-in screen on every gated geog491.org page (`SDS_COURSE = "geog491"`). |
| `assets/questions.html` | "Ask a question" on highlighted text, and **My questions**. |
| `assets/polls.html` | Poll and survey banner, and the students' **Polls** list. |
| `assets/quiz/` | The chapter quiz engine (results go to `record_chapter_quiz_answer`; the weekly top-ten leaderboard after each quiz comes from `quiz_week_leaderboard`). |
| `assets/notifications.html` | The students' **Notifications** button (announcements as push notifications). |
| `admin/index.html` | The admin page at https://geog491.org/admin/. It's the same page as geog215.org/admin/ (both show every course you teach); this copy shows GEOG 491's page titles and lists its quizzes in book order (`BOOK_ORDER`). It also has a **Weekly quizzes** tab (`admin_quiz_week`) that geog215.org/admin/ doesn't have yet. |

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

## Things that stay GEOG 215-branded

- Sign-in emails come from `login@mail.geog215.org`, and question emails from
  `questions@mail.geog215.org` (the "From" name uses the course title, so it
  reads "GEOG 491 Questions"). Sending from `mail.geog491.org` would need a
  new Resend domain and, for sign-in email, a different SMTP sender for the
  whole Supabase project, so it isn't worth changing.
- The questions email's "Answer on the admin page" link points to
  geog215.org/admin/, which works for every course.
