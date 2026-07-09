"""
Stripe integration: creating Checkout sessions and handling webhooks
that keep our `subscriptions` table in sync with what's actually
happening in Stripe (payment succeeded, subscription canceled, etc.).

This runs in Stripe TEST MODE by default — whatever key you paste into
STRIPE_SECRET_KEY determines that (test keys start with sk_test_...).
No real money moves until you swap in live keys.
"""

from functools import wraps

import stripe
from flask import redirect, url_for, flash

from config import STRIPE_SECRET_KEY, STRIPE_PRICE_ID, STRIPE_WEBHOOK_SECRET, BASE_URL
from auth import current_user
import db

stripe.api_key = STRIPE_SECRET_KEY


def create_checkout_session(user_id: str, user_email: str) -> str:
    """Creates a Stripe Checkout session for the subscription price and
    returns the URL to redirect the user to."""
    checkout_session = stripe.checkout.Session.create(
        mode="subscription",
        payment_method_types=["card"],
        line_items=[{"price": STRIPE_PRICE_ID, "quantity": 1}],
        customer_email=user_email,
        client_reference_id=user_id,  # lets the webhook tie this back to our user
        success_url=f"{BASE_URL}/app?checkout=success",
        cancel_url=f"{BASE_URL}/pricing?checkout=cancelled",
    )
    return checkout_session.url


def create_billing_portal_session(customer_id: str) -> str:
    """Returns a URL to Stripe's hosted billing portal, where a user can
    update payment info or cancel their subscription themselves."""
    portal_session = stripe.billing_portal.Session.create(
        customer=customer_id,
        return_url=f"{BASE_URL}/account",
    )
    return portal_session.url


def handle_webhook_event(payload: bytes, sig_header: str):
    """Verifies and processes a Stripe webhook event. Raises on invalid
    signature so the route can return a 400."""
    event = stripe.Webhook.construct_event(payload, sig_header, STRIPE_WEBHOOK_SECRET)
    event_type = event["type"]
    obj = event["data"]["object"]

    if event_type == "checkout.session.completed":
        user_id = obj.get("client_reference_id")
        if user_id:
            db.upsert_subscription(
                user_id,
                stripe_customer_id=obj.get("customer"),
                stripe_subscription_id=obj.get("subscription"),
                status="active",
                plan="standard",
            )

    elif event_type in ("customer.subscription.updated", "customer.subscription.deleted"):
        customer_id = obj.get("customer")
        user_id = db.find_user_id_by_stripe_customer(customer_id)
        if user_id:
            stripe_status = obj.get("status")  # active, past_due, canceled, etc.
            status = "active" if stripe_status == "active" else (
                "canceled" if event_type == "customer.subscription.deleted" else stripe_status
            )
            db.upsert_subscription(
                user_id,
                stripe_customer_id=customer_id,
                stripe_subscription_id=obj.get("id"),
                status=status,
            )

    return event_type


def subscription_required(view_func):
    """Route decorator: requires both login AND an active subscription.
    Put @login_required above this if you want a clean redirect to
    /login for logged-out users first."""
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        user = current_user()
        if not user:
            flash("Log in to continue.", "error")
            return redirect(url_for("login"))
        if not db.is_subscription_active(user["id"]):
            flash("An active subscription is required.", "error")
            return redirect(url_for("pricing"))
        return view_func(*args, **kwargs)
    return wrapped
