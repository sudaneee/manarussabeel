# Manarus Sabeel — School Management System

**منار السبيل لتحفيظ القرآن** · Manarus Sabeel School for Memorization of the
Glorious Qur'an, No. 5 Yarima Dalhatu Crescent, off Chaza Road, Suleja,
Niger State.

A Django (server-side rendered) website and school management system,
adapted from the Glittering Field Academy platform. It has:

- **Public website**: home (hero photo, school video, programmes), About,
  Programmes, Student Life, Gallery (photos + video), News, Contact,
  Admissions (with the downloadable flyer). Green and gold brand colours
  are taken from the school logo, and the Arabic name and motto are shown
  in Amiri.
- **The five Tahfeez sections** as the class structure (`SchoolClass.level`):
  CTS (Children), FTT (Fast Track), ES (Evening), WKS (Weekend),
  WTS (Women). Each section has classes (e.g. CTS Year 1–4), and
  each class has halaqah groups (Sections A/B).
- **Hifz tracker** (`tahfiz/` app): teachers record each student's daily
  recitation (sabaq / sabqi / manzil) by surah and ayah range with a
  rating and mistake count, and mark each juz' complete when it is tested.
  Parents and students see a 30-juz' progress grid and the full recitation
  history, and the report card includes a Hifz summary.
- Online admissions, ZainPay fee payments, attendance, results, report cards
  (PDF), announcements/events, reports, and a Superadmin Console. All of
  these are carried over from the Glittering platform.

Where the school's media lives: `assets/images/brand/` (logo, favicon, logo
card used as the video poster), `assets/images/gallery/` (photos + flyer),
`assets/video/manarus-sabeel.mp4`. To add a gallery photo, drop the file in
`assets/images/gallery/` and add one line to `GALLERY_PHOTOS` in
`website/views.py`.

**Before going live, replace:** the placeholder fee amounts
(`finance/management/commands/seed_fee_structures.py`, or edit them in
Console → Fee Structures), and set the school's email and bank details in
Portal → Settings. Review all website text in Console → Page Text / Content
Cards.

## Local development setup

```bash
python -m venv venv
venv\Scripts\activate          # Windows — venv/bin/activate on macOS/Linux
pip install -r requirements.txt

copy .env.example .env         # cp on macOS/Linux — then fill in real values

python manage.py migrate
python manage.py seed_demo_users       # the 4 demo login accounts
python manage.py seed_academics        # session/term, the 5 Tahfeez sections, classes, halaqat, subjects
python manage.py seed_website_content  # starting website text (editable in the Console)
python manage.py seed_fee_structures   # PLACEHOLDER fees, replace before go-live
python manage.py seed_grade_boundaries # A–F grading
python manage.py seed_demo_people      # links demo accounts to real records
python manage.py seed_demo_data        # bulk demo students/teachers/results/attendance/invoices/Hifz records

python manage.py runserver
```

Or, after the first `seed_demo_users`, `python manage.py reset_demo_data`
runs every seed step above (except `seed_demo_users`) in the correct order
in one go — this is also what the **Settings → Reset Demo Data** button in
the app calls.

## Demo logins

| Role          | Email               | Password     |
|---------------|----------------------|--------------|
| Administrator | admin@manar.test     | admin123     |
| Teacher       | teacher@manar.test   | teacher123   |
| Parent        | parent@manar.test    | parent123    |
| Student       | student@manar.test   | student123   |

## Running the tests

```bash
python manage.py test
```

The tests cover: the Hifz tracker (permissions, ayah validation, juz' progress), Zainpay webhook signature verification and idempotency,
the fee-structure snapshot/versioning guarantee (the core requirement —
changing fees must never alter an already-issued invoice), the admission
application wizard, attendance/results access control, and the demo-data
reset command's safety guarantees (never touches user accounts or school
configuration).

## Project layout

```
glittering/
├── manage.py
├── config/            # Django project settings/urls
├── accounts/          # custom User (role field), auth, role_required decorator
├── website/           # public site + SchoolSettings singleton + Contact form
├── admissions/        # Application wizard, admin review workflow, tracking
├── payments/          # ZainPay client (payments/services.py) + webhook — shared
│                         by admission fees and termly fees
├── academics/          # Sessions, Terms, Classes, Sections, Subjects, FeeBands
├── students/           # Student, Guardian
├── staff/               # Teacher
├── attendance/          # Mark attendance, records
├── results/              # Result entry (auto-graded), report cards
├── finance/              # FeeStructure (versioned), Invoice, Payment — termly fees
├── communication/        # Announcements, Events
├── portal/                # Role-based dashboard home, Reports, Settings
├── templates/              # base.html, base_public.html, base_dashboard.html + partials
└── assets/                  # the original prototype's CSS/JS, served as static files
```

## ZainPay configuration

Set these in `.env` (see `.env.example` for the full list with comments):

```
ZAINPAY_PUBLIC_KEY=
ZAINPAY_ZAINBOX_CODE=
ZAINPAY_BASE_URL=https://sandbox.zainpay.ng   # https://api.zainpay.ng in production
ZAINPAY_CALLBACK_URL=
ZAINPAY_SECRET_KEY=                            # verifies the webhook's HMAC signature
ZAINPAY_RECONCILE_LOOKBACK_HOURS=720
```

Create a **dedicated Zainpay merchant account/zainbox for Manarus Sabeel** —
do not reuse credentials from another project. Both admission-fee and
termly-fee payments go through the same `payments/services.py` client and
the same webhook endpoint (`/payments/zainpay/callback/`).

Run `python manage.py reconcile_zainpay` on a schedule (every 5 minutes is
what ZainPay's own docs recommend) as a safety net for any payment whose
webhook never arrived:

```cron
*/5 * * * * /path/to/venv/bin/python /path/to/manage.py reconcile_zainpay >> reconcile_zainpay.log 2>&1
```

## Deployment checklist

1. **Environment**
   - `DEBUG=False`
   - `SECRET_KEY` — generate a fresh one (`django.core.management.utils.get_random_secret_key()`), never reuse the dev value
   - `ALLOWED_HOSTS` — your real domain(s), not `*`
   - `SITE_URL` — the public HTTPS URL (used to build links in emails/webhooks with no request object)
   - `ZAINPAY_BASE_URL=https://api.zainpay.ng`, `ZAINPAY_CALLBACK_URL` pointing at the live domain
2. **Database** — SQLite ships by default and is fine at this school's scale; swap `DATABASES` for Postgres in `config/settings.py` if concurrent-write load ever demands it. Either way, back up `db.sqlite3` (or the Postgres DB) regularly — it holds admissions, results, and payment records.
3. **Static & media files**
   ```bash
   python manage.py collectstatic --noinput
   ```
   WhiteNoise serves static files directly from the WSGI process (no separate static server needed); switch `STORAGES['staticfiles']` from `CompressedStaticFilesStorage` to `CompressedManifestStaticFilesStorage` once `collectstatic` is a standard part of your deploy, for cache-busted filenames. `MEDIA_ROOT` (student photos, application documents) needs its own backup — it's real user-uploaded data.
4. **Run with gunicorn behind a reverse proxy** (nginx/Caddy terminating TLS):
   ```bash
   gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 3
   ```
5. **HTTPS** — once TLS is confirmed working end-to-end, set `SECURE_SSL_REDIRECT=True`, `SESSION_COOKIE_SECURE=True`, `CSRF_COOKIE_SECURE=True` in settings.
6. **Migrations**: `python manage.py migrate` on every deploy.
7. **First deploy only**: `seed_demo_users` (or create a real superuser with `createsuperuser` instead, if you don't want the demo accounts in production), `seed_academics`, `seed_fee_structures`, `seed_grade_boundaries` — then let the school's own admin staff take it from there through the app. Do **not** run `reset_demo_data` against a production database with real records — it deletes students, results, attendance, invoices and payments.
8. **Cron**: `reconcile_zainpay` as above.
