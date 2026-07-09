# Insight Report Generator — SaaS demo

A hosted, subscription-gated version of the report tool: users sign up,
subscribe ($29/mo in Stripe test mode), then generate research reports
and download them as Word documents.

This is built as a **demo to validate interest** — it runs on Stripe
test mode (no real charges) so you can show it to prospective
customers, watch someone go through signup → checkout → generate a
report, and see if the idea has legs before investing in a fully
production-hardened version.

## What's in this folder

- `app.py` — the Flask app and all routes
- `auth.py` — Supabase signup/login/session handling
- `billing.py` — Stripe Checkout, webhook handling, billing portal
- `db.py` — reads/writes the `subscriptions` table in Supabase
- `report_engine.py` / `prompts.py` / `report_builder.py` — the actual
  report generation (Claude API call + Word doc export)
- `templates/`, `static/` — the web pages
- `supabase_schema.sql` — the one table this needs, as a SQL script
- `.env.example` — every environment variable you need to set

## Setup — do this once

### 1. Supabase (accounts + database)

1. Go to supabase.com, create a free account and a new project.
2. In your new project: **Settings → API** — copy the **Project URL**,
   the **anon public key**, and the **service_role key**. These map to
   `SUPABASE_URL`, `SUPABASE_ANON_KEY`, and `SUPABASE_SERVICE_ROLE_KEY`.
3. **Authentication → Providers → Email** — for a demo, turn OFF
   "Confirm email" so test users can log in immediately after signing
   up without checking an inbox. (Turn it back on before taking real
   payments.)
4. **SQL Editor → New query** — paste the contents of
   `supabase_schema.sql` and run it. This creates the `subscriptions`
   table that tracks who's paid.

### 2. Stripe (subscriptions, test mode)

1. Go to stripe.com, create a free account. Make sure you're in
   **Test mode** (toggle top-right of the dashboard).
2. **Product catalog → Add product.** Name it (e.g. "Insight Report
   Generator — Standard"), set a recurring monthly price (e.g. $29),
   save. Copy the **Price ID** (starts with `price_...`) into
   `STRIPE_PRICE_ID`.
3. **Developers → API keys** — copy the test **Secret key**
   (`sk_test_...`) into `STRIPE_SECRET_KEY` and the **Publishable key**
   (`pk_test_...`) into `STRIPE_PUBLISHABLE_KEY`.
4. **Developers → Webhooks → Add endpoint.** URL is
   `https://YOUR-RENDER-URL/webhook/stripe` (you'll get this URL after
   deploying in step 4 below — come back to this step then). Select
   these events: `checkout.session.completed`,
   `customer.subscription.updated`, `customer.subscription.deleted`.
   Copy the **Signing secret** (`whsec_...`) into
   `STRIPE_WEBHOOK_SECRET`.
5. **Customer portal** (needed for the "Manage subscription" button):
   **Settings → Billing → Customer portal** — click Activate.

### 3. Anthropic

Same as before: get a key from console.anthropic.com and put it in
`ANTHROPIC_API_KEY`.

### 4. Deploy to Render

1. Push this folder to a GitHub repo.
2. Go to render.com, create a free account, **New → Web Service**,
   connect your repo.
3. Build command: `pip install -r requirements.txt`
   Start command: `gunicorn app:app`
4. In **Environment**, add every variable from `.env.example` with
   your real values. Set `BASE_URL` to the Render URL Render gives you
   (e.g. `https://insight-reports.onrender.com`) — you'll see this URL
   once the first deploy finishes; update the env var and redeploy if
   needed.
5. Go back to Stripe's webhook setup (step 2.4 above) and paste in the
   real `https://YOUR-RENDER-URL/webhook/stripe` URL now that you have it.

### 5. Test the full flow

1. Visit your Render URL, sign up with a test email.
2. Go to Pricing → Subscribe. Use Stripe's test card
   `4242 4242 4242 4242`, any future expiry, any CVC.
3. You should land back on `/app` with an active subscription.
4. Paste in some research notes, generate a report, download the Word
   doc.
5. Check **Account** — subscription status should show "active", and
   "Manage subscription" should open Stripe's billing portal.

## Running it locally first (recommended before deploying)

```
cd saas
cp .env.example .env   # then fill in real values
pip install -r requirements.txt
flask --app app run --debug
```

For local Stripe webhooks, install the Stripe CLI and run
`stripe listen --forward-to localhost:5000/webhook/stripe` — it'll
print a webhook signing secret to use as `STRIPE_WEBHOOK_SECRET` while
testing locally.

## Before this takes real money

This is explicitly a validation demo, not a production-ready billing
system. Before switching Stripe to live mode and charging real cards:

- Turn Supabase email confirmation back on.
- Add rate limiting / usage caps so one subscriber can't hammer the
  Claude API and blow through your costs.
- Add proper error monitoring (e.g. Sentry) — right now failures show
  a flash message and nothing else.
- Review Stripe's webhook retry/idempotency behavior — this handler
  doesn't currently dedupe repeated webhook deliveries.
- Get a real Terms of Service / Privacy Policy page if you're taking
  payments and storing user data.
