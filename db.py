"""
Reads/writes the `subscriptions` table in Supabase (see supabase_schema.sql).

Uses the SERVICE ROLE key (not the anon key) because writes happen from
our server in response to Stripe webhooks, not from a logged-in user's
browser session — the service role key bypasses row-level security so
the webhook can update any user's row.
"""

from supabase import create_client, Client
from config import SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY

_admin: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY)


def get_subscription(user_id: str):
    """Returns the subscription row for a user, or None."""
    res = _admin.table("subscriptions").select("*").eq("user_id", user_id).execute()
    rows = res.data or []
    return rows[0] if rows else None


def is_subscription_active(user_id: str) -> bool:
    sub = get_subscription(user_id)
    return bool(sub and sub.get("status") == "active")


def upsert_subscription(user_id: str, **fields):
    """Creates or updates a user's subscription row. fields can include
    stripe_customer_id, stripe_subscription_id, status, plan."""
    row = {"user_id": user_id, **fields}
    _admin.table("subscriptions").upsert(row, on_conflict="user_id").execute()


def find_user_id_by_stripe_customer(customer_id: str):
    res = (
        _admin.table("subscriptions")
        .select("user_id")
        .eq("stripe_customer_id", customer_id)
        .execute()
    )
    rows = res.data or []
    return rows[0]["user_id"] if rows else None
