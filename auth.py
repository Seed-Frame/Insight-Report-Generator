"""
Auth helpers built on Supabase Auth.

Supabase handles the hard parts (password hashing, email verification,
password reset emails) — this module just wraps their client so the
rest of the app can call simple functions like sign_up(), sign_in(),
and current_user().

Session strategy: after a successful Supabase login, we store the
user's id, email, and Supabase access token in the Flask session
(a signed cookie). We don't touch passwords ourselves — Supabase does.
"""

from functools import wraps

from flask import session, redirect, url_for, flash
from supabase import create_client, Client

from config import SUPABASE_URL, SUPABASE_ANON_KEY

_supabase: Client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)


def sign_up(email: str, password: str):
    """Returns (success: bool, message: str)."""
    try:
        _supabase.auth.sign_up({"email": email, "password": password})
        return True, "Account created. Check your email to confirm, then log in."
    except Exception as e:
        return False, str(e)


def sign_in(email: str, password: str):
    """On success, populates the Flask session and returns (True, None).
    On failure, returns (False, error_message)."""
    try:
        result = _supabase.auth.sign_in_with_password({"email": email, "password": password})
        user = result.user
        session["user_id"] = user.id
        session["user_email"] = user.email
        session["access_token"] = result.session.access_token
        return True, None
    except Exception as e:
        return False, str(e)


def sign_out():
    session.clear()


def current_user():
    """Returns a small dict {id, email} if logged in, else None."""
    if "user_id" in session:
        return {"id": session["user_id"], "email": session.get("user_email")}
    return None


def login_required(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not current_user():
            flash("Log in to continue.", "error")
            return redirect(url_for("login"))
        return view_func(*args, **kwargs)
    return wrapped
