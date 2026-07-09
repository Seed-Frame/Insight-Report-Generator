# Insight Report Generator — Complete Setup Guide

This walks through every click needed to get the app running, first on
your own computer, then live on the internet. No prior coding or
web-hosting experience assumed. Do the parts in order — later parts
depend on earlier ones.

You'll end up with five accounts (all free to create):
1. GitHub — stores your code
2. Supabase — handles user accounts and the database
3. Stripe — handles subscription payments (test mode, no real money)
4. Anthropic — powers the report generation
5. Render — hosts the live website

---

## Part 1 — Install Python (skip if you already have it)

1. Go to **python.org/downloads** and click the big "Download Python"
   button.
2. Open the downloaded installer.
   - **Windows:** on the first screen, check the box at the bottom
     that says **"Add python.exe to PATH"** before clicking Install.
     This step is easy to miss and causes problems later if skipped.
   - **Mac:** run the installer normally, no special box to check.
3. To confirm it worked, open a terminal:
   - **Windows:** press the Windows key, type `cmd`, press Enter.
   - **Mac:** press Cmd+Space, type `terminal`, press Enter.
4. Type `python3 --version` and press Enter (on Windows, try `python --version`
   if that doesn't work). You should see something like `Python 3.11.4`.
   If you see an error instead, the install didn't finish correctly —
   re-run the installer.

---

## Part 2 — Put the code on GitHub

Render (the hosting service) deploys your app by connecting to a
GitHub repository, so the code needs to live there first.

1. Go to **github.com** and click **Sign up**. Create a free account.
2. Once logged in, click the **+** icon top-right → **New repository**.
3. Name it something like `insight-report-generator`. Leave it
   **Public** or **Private** (either works — Private just means
   strangers can't view your code). Don't check any of the boxes
   about adding a README or .gitignore. Click **Create repository**.
4. GitHub will show you an empty repository with an "uploading an
   existing file" link — click it (or find **Add file → Upload
   files** near the top of the page).
5. On your computer, open the `saas` folder you downloaded from this
   chat. Select every file and folder inside it (`app.py`, `auth.py`,
   `templates`, `static`, everything) and drag them all into the
   GitHub upload box in your browser.
   - Note: your `.env` file has real secrets in it once you fill it
     in later — **do not upload `.env` to GitHub**. Leave it off the
     selection, or delete it from the upload list if it gets added.
     `.env.example` (no real secrets) is fine to upload.
6. Scroll down, click **Commit changes**. Your code is now on GitHub.

---

## Part 3 — Supabase (user accounts + database)

1. Go to **supabase.com** → **Start your project** → sign up (you can
   use your GitHub account to sign up faster).
2. Click **New project**. Pick any organization name, name the
   project (e.g. `insight-reports`), set a database password (save it
   somewhere — you won't need to type it again for this setup, but
   keep it just in case), pick the region closest to you, click
   **Create new project**. Wait about a minute while it sets up.
3. Once it's ready, look at the left sidebar and click the gear icon
   **Project Settings**, then **API** in the settings menu.
4. You'll see three things — keep this browser tab open, you'll copy
   these into your `.env` file in Part 6:
   - **Project URL** (looks like `https://abcxyzcompany.supabase.co`)
   - **anon public** key (a long string under "Project API keys")
   - **service_role** key (also under "Project API keys" — click
     "Reveal" if it's hidden). Keep this one especially private, it
     has full access to your database.
5. In the left sidebar, click **Authentication**, then **Providers**,
   then click on **Email**. Find the toggle for **"Confirm email"**
   and turn it **off**. (This lets test users log in right after
   signing up without needing to click a confirmation link — turn it
   back on later before accepting real customers.) Click **Save**.
6. In the left sidebar, click **SQL Editor**, then **New query**.
7. Open the file `supabase_schema.sql` from your downloaded `saas`
   folder in any text editor, copy all its contents, and paste them
   into the SQL Editor box on the Supabase website.
8. Click **Run** (bottom right, or Cmd/Ctrl+Enter). You should see a
   "Success" message. This created the table that tracks who's paid.

---

## Part 4 — Stripe (subscription payments, test mode)

1. Go to **stripe.com** → **Start now** / **Sign up**. Create a free
   account (you can skip business details for now — a "Skip for now"
   or "Complete later" option usually appears).
2. Once in the dashboard, look at the top-right corner for a toggle
   labeled **Test mode**. Make sure it's turned **on**. Everything
   below happens in test mode — no real cards are charged.
3. In the left sidebar, find **Product catalog** (sometimes just
   labeled "Products"). Click **+ Add product**.
4. Fill in:
   - Name: `Insight Report Generator — Standard` (or anything you like)
   - Pricing: select **Recurring**, set the amount (e.g. `29.00`),
     billing period **Monthly**.
5. Click **Save product** (or **Add product**).
6. On the product page that appears, find the **Price** section and
   click on the price you just created. Copy the **Price ID** — it
   looks like `price_1AbCdEfGhIjKlMnO`. Save this for Part 6.
7. In the left sidebar, click **Developers**, then **API keys**.
   You'll see:
   - **Publishable key** (starts with `pk_test_`)
   - **Secret key** (starts with `sk_test_` — click "Reveal test key")
   Copy both for Part 6.
8. Still under **Developers**, click **Webhooks** → **Add endpoint**.
   - For **Endpoint URL**, type a placeholder for now:
     `https://placeholder.onrender.com/webhook/stripe`
     (you'll come back and fix this with your real URL in Part 8,
     after Render gives you one).
   - Under **Select events to listen to**, search for and check:
     `checkout.session.completed`, `customer.subscription.updated`,
     `customer.subscription.deleted`.
   - Click **Add endpoint**.
   - On the page that appears, find **Signing secret**, click
     **Reveal**, and copy it (starts with `whsec_`). Save for Part 6.
9. In the left sidebar, click **Settings** → **Billing** →
   **Customer portal**. Click **Activate test link** (or similar —
   button wording varies). This lets subscribers manage/cancel their
   own subscription later.

---

## Part 5 — Anthropic API key

1. Go to **console.anthropic.com** and sign up or log in.
2. In the left sidebar, click **API Keys**.
3. Click **Create Key**, give it any name, click **Create Key** again
   to confirm. Copy the key immediately (starts with `sk-ant-`) — you
   won't be able to see it again after leaving the page.
4. Click **Billing** in the sidebar and add a small amount of credit
   (a few dollars covers a large number of test reports).

---

## Part 6 — Fill in your `.env` file

1. Find the `.env` file inside your downloaded `saas` folder (it may
   be hidden — see the note below if you can't find it).
2. Open it in any text editor (Notepad, TextEdit, VS Code, etc.) —
   right-click the file → **Open with**.
3. Replace each placeholder after the `=` sign with the real value you
   copied in Parts 3–5. When you're done it should look like this
   (with your own real values, not these examples):

```
FLASK_SECRET_KEY=any-random-string-you-make-up-here
SUPABASE_URL=https://abcxyzcompany.supabase.co
SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
SUPABASE_SERVICE_ROLE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
STRIPE_SECRET_KEY=sk_test_51AbC...
STRIPE_PUBLISHABLE_KEY=pk_test_51AbC...
STRIPE_PRICE_ID=price_1AbCdEfGhIjKlMnO
STRIPE_WEBHOOK_SECRET=whsec_AbCdEfGh...
ANTHROPIC_API_KEY=sk-ant-AbCdEfGh...
BASE_URL=http://localhost:5000
```

4. Save the file (keep the filename exactly `.env` — don't let your
   editor add `.txt` to the end; if using Notepad, choose "All Files"
   as the save type and type `.env` as the filename).

**Can't see the `.env` file?** Files starting with a dot are hidden
by your operating system by default.
- **Mac Finder:** press **Cmd+Shift+.** to reveal hidden files.
- **Windows Explorer:** go to the **View** tab → check **Hidden items**.
- Easiest option: open the whole `saas` folder in a code editor like
  **VS Code** (free, code.visualstudio.com) — it shows hidden files
  in its sidebar by default.

---

## Part 7 — Run it on your own computer first

Testing locally before deploying makes it much easier to catch
mistakes.

1. Open a terminal (see Part 1 for how).
2. Navigate into the folder. Type `cd ` (with a trailing space), then
   drag the `saas` folder from your file explorer into the terminal
   window — it'll auto-fill the path. Press Enter.
3. Install the required packages by typing:
   ```
   pip install -r requirements.txt
   ```
   (If that fails on Mac, try `pip3 install -r requirements.txt`.)
4. Start the app:
   ```
   flask --app app run --debug
   ```
5. You should see a message like `Running on http://127.0.0.1:5000`.
   Open that address in your web browser.
6. Try signing up with a test email, then visit Pricing and subscribe
   using Stripe's test card: card number `4242 4242 4242 4242`, any
   future expiry date (e.g. `12/34`), any 3-digit CVC, any billing zip.
7. If everything works — signup, subscribe, generate a report, and
   download the Word doc — you're ready to deploy. If something
   breaks, the terminal window will usually show a red error message
   explaining what went wrong; that's the most useful clue for fixing it.
8. When done testing, go back to the terminal and press **Ctrl+C** to
   stop the app.

---

## Part 8 — Deploy to Render (make it live on the internet)

1. Go to **render.com** → sign up (using your GitHub account is
   fastest, since it lets Render see your repositories).
2. Click **New** → **Web Service**.
3. Find and select the GitHub repository you created in Part 2
   (`insight-report-generator`). You may need to click **Configure
   account** and grant Render access to it first.
4. Fill in:
   - **Root Directory**: `saas` (important — your code is inside a
     `saas` subfolder, not at the top level of the repo)
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Instance Type**: Free is fine for testing
5. Scroll down to **Environment Variables**. Click **Add Environment
   Variable** and add each line from your `.env` file one at a time —
   the name goes on the left (e.g. `SUPABASE_URL`), the value on the
   right. Add all nine of them.
   - For `BASE_URL`, leave it blank for now — you'll fill it in after
     the next step once you know your real Render URL.
6. Click **Create Web Service**. Render will start building — this
   takes a few minutes. Watch the log; when it says something like
   "Your service is live", it's done.
7. At the top of the Render page, you'll see your app's URL — it
   looks like `https://insight-report-generator.onrender.com`. Copy it.
8. Go back into your Render service's **Environment** tab, edit
   `BASE_URL` to be that exact URL (no trailing slash), and save. This
   triggers a quick redeploy automatically.

---

## Part 9 — Connect the real webhook URL

Now that you have your real Render URL, go back and fix the
placeholder from Part 4:

1. In Stripe, go to **Developers → Webhooks**, click on the endpoint
   you created earlier.
2. Click the three-dot menu or **Update details**, and change the
   URL from the placeholder to
   `https://your-real-render-url.onrender.com/webhook/stripe`.
3. Save.

---

## Part 10 — Test the live app

1. Visit your Render URL in a browser.
2. Sign up with a (real or test) email.
3. Go to Pricing → Subscribe → pay with the test card
   `4242 4242 4242 4242` again.
4. You should land back in the app with an active subscription.
   Generate a report, download the Word doc.
5. Check the **Account** page — status should say "active," and
   "Manage subscription" should open Stripe's billing portal.

If the subscription doesn't activate after checkout, the most common
cause is the Stripe webhook URL being wrong or the events not being
selected correctly — double check Part 4, step 8 and Part 9.

---

## Troubleshooting

- **"Module not found" error when running locally**: re-run
  `pip install -r requirements.txt` inside the `saas` folder.
- **Render build fails**: check the **Root Directory** setting is
  `saas`, not blank.
- **Signup works but login says invalid credentials**: check that
  "Confirm email" is turned off in Supabase (Part 3, step 5), or check
  your email for a confirmation link if you left it on.
- **Subscribed in Stripe but app still says inactive**: the webhook
  isn't reaching your app — recheck the webhook URL in Stripe matches
  your real Render URL exactly, including `/webhook/stripe` at the end.
- **Report generation fails**: check your Anthropic account has
  billing credit added (Part 5, step 4).

## When you're ready for real customers

This setup uses Stripe test mode. To accept real payments: switch the
Test mode toggle off in Stripe, repeat Part 4 with your live keys
(you'll need to submit business details to Stripe first), update your
Render environment variables with the live keys, and turn Supabase's
"Confirm email" back on.
