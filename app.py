"""
Insight Report Generator — SaaS demo
--------------------------------------
Flask app: landing page -> signup/login (Supabase Auth) -> pricing page
with Stripe Checkout (test mode) -> subscription-gated report generator
(Claude API) -> download as Word doc.

Run locally with:
    flask --app app run --debug

See README.md for the full setup (Supabase project, Stripe test
product, environment variables, deploying to Render).
"""

from flask import Flask, render_template, request, redirect, url_for, flash, session, send_file

from config import FLASK_SECRET_KEY, STRIPE_PUBLISHABLE_KEY
import auth
import db
import billing
from report_engine import generate_report, ReportGenerationError
from report_builder import build_docx

app = Flask(__name__)
app.secret_key = FLASK_SECRET_KEY


# --- Public pages -------------------------------------------------------

@app.route("/")
def index():
    return render_template("index.html", user=auth.current_user())


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        success, message = auth.sign_up(email, password)
        flash(message, "success" if success else "error")
        if success:
            return redirect(url_for("login"))
    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        success, error = auth.sign_in(email, password)
        if success:
            return redirect(url_for("app_page"))
        flash(error or "Login failed.", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    auth.sign_out()
    return redirect(url_for("index"))


# --- Billing --------------------------------------------------------------

@app.route("/pricing")
def pricing():
    return render_template("pricing.html", user=auth.current_user())


@app.route("/checkout")
@auth.login_required
def checkout():
    user = auth.current_user()
    checkout_url = billing.create_checkout_session(user["id"], user["email"])
    return redirect(checkout_url)


@app.route("/webhook/stripe", methods=["POST"])
def stripe_webhook():
    payload = request.get_data()
    sig_header = request.headers.get("Stripe-Signature", "")
    try:
        event_type = billing.handle_webhook_event(payload, sig_header)
        return {"status": "ok", "event": event_type}, 200
    except Exception as e:
        return {"error": str(e)}, 400


@app.route("/account")
@auth.login_required
def account():
    user = auth.current_user()
    subscription = db.get_subscription(user["id"])
    return render_template("account.html", user=user, subscription=subscription)


@app.route("/billing-portal")
@auth.login_required
def billing_portal():
    user = auth.current_user()
    subscription = db.get_subscription(user["id"])
    if not subscription or not subscription.get("stripe_customer_id"):
        flash("No billing account found yet.", "error")
        return redirect(url_for("pricing"))
    portal_url = billing.create_billing_portal_session(subscription["stripe_customer_id"])
    return redirect(portal_url)


# --- The actual product: report generation --------------------------------

@app.route("/app", methods=["GET", "POST"])
@billing.subscription_required
def app_page():
    report = session.get("last_report")
    error = None

    if request.method == "POST":
        client_name = request.form.get("client_name", "")
        industry = request.form.get("industry", "")
        focus = request.form.get("focus", "")
        raw_notes = request.form.get("raw_notes", "")

        if not raw_notes.strip():
            error = "Paste in some raw research material first."
        else:
            try:
                report = generate_report(client_name, industry, focus, raw_notes)
                session["last_report"] = report
                session["last_client_name"] = client_name
                session["last_industry"] = industry
            except ReportGenerationError as e:
                error = str(e)

    return render_template(
        "app.html",
        report=report,
        error=error,
        client_name=session.get("last_client_name", ""),
        industry=session.get("last_industry", ""),
    )


@app.route("/download")
@billing.subscription_required
def download():
    report = session.get("last_report")
    if not report:
        flash("Generate a report first.", "error")
        return redirect(url_for("app_page"))

    buffer = build_docx(
        report,
        client_name=session.get("last_client_name", ""),
        industry=session.get("last_industry", ""),
    )
    filename = f"{(session.get('last_client_name') or 'insight_report').replace(' ', '_').lower()}_report.docx"
    return send_file(
        buffer,
        as_attachment=True,
        download_name=filename,
        mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )


if __name__ == "__main__":
    app.run(debug=True)
