# web_app/auth.py
# Google sign-in, and the check that runs before every page.

import logging
from functools import wraps

from authlib.integrations.base_client import OAuthError
from authlib.integrations.flask_client import OAuth
from flask import (
    Blueprint, abort, current_app, flash, g, redirect, render_template, request, session, url_for,
)
from joserfc.errors import JoseError
from requests import RequestException

from app.members import BOARD, clean_email, find_user, parse_members
from app.settings import parse_board
from web_app.data import get_data

log = logging.getLogger(__name__)

auth_routes = Blueprint("auth_routes", __name__)

oauth = OAuth()
oauth.register(
    "google",  # the ID and secret come from GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_kwargs={"scope": "openid email profile", "timeout": 15},
)

# besides public_routes.py, every other page needs a sign-in, including any page added later
PUBLIC_ENDPOINTS = {"static", "auth_routes.login", "auth_routes.start_google", "auth_routes.google_callback"}


@auth_routes.before_app_request
def require_sign_in():
    """Looks the person up on the member list for every page, so removing someone ends their access."""
    g.user = None
    if (request.endpoint is None or request.endpoint in PUBLIC_ENDPOINTS
            or request.blueprint == "public_routes"):
        return None

    email = session.get("email")
    if not email:
        if request.method == "GET":
            session["next"] = request.full_path.rstrip("?")
        return redirect(url_for("auth_routes.login"))

    try:
        members = parse_members(get_data().members.rows())
        added_board = parse_board(get_data().board.rows())
    except Exception:
        log.exception("Couldn't read the member list")
        return render_template(
            "message.html", title="The portal is having trouble",
            message="We couldn't check the member list just now. Try again in a minute."), 503

    g.members = members
    g.added_board = added_board  # {email: name}, from the Board members page
    g.user = find_user(members, email, {**dict.fromkeys(current_app.config["BOARD_EMAILS"], ""), **added_board})
    if g.user is None:
        session.clear()
        return render_template("denied.html", email=email), 403
    return None


def board_required(view):
    """Put @board_required under a route to make it board-only."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user["role"] != BOARD:
            abort(403)
        return view(*args, **kwargs)
    return wrapped


def safe_next(path):
    """Only ever send people to a page on this site. Browsers read /\\ like //, which leaves the site."""
    if (path and path.startswith("/") and not path.startswith("//")
            and "\\" not in path and not any(ord(ch) <= 32 for ch in path)):
        return path
    return url_for("home_routes.home")


def sign_in(email):
    next_page = safe_next(session.get("next"))
    session.clear()
    session.permanent = True
    session["email"] = clean_email(email)
    return redirect(next_page)


@auth_routes.route("/login")
def login():
    if session.get("email"):
        return redirect(url_for("home_routes.home"))
    return render_template("login.html", ready=bool(current_app.config["GOOGLE_CLIENT_ID"]))


@auth_routes.route("/login/google", methods=["POST"])
def start_google():
    domains = current_app.config["ALLOWED_EMAIL_DOMAINS"]
    options = {"hd": next(iter(domains))} if len(domains) == 1 else {}  # only offers Georgetown accounts
    try:
        return oauth.google.authorize_redirect(
            url_for("auth_routes.google_callback", _external=True), prompt="select_account", **options)
    except RequestException:
        log.exception("Couldn't reach Google")
        flash("Couldn't reach Google to sign you in. Try again in a minute.", "danger")
        return redirect(url_for("auth_routes.login"))


@auth_routes.route("/login/callback")
def google_callback():
    try:
        profile = oauth.google.authorize_access_token().get("userinfo") or {}
    except (OAuthError, JoseError, RequestException):
        log.warning("Google sign-in failed", exc_info=True)
        flash("Google sign-in didn't finish. Try again.", "danger")
        return redirect(url_for("auth_routes.login"))

    # "hd" is set by Google only for accounts the school manages, unlike the text of the address
    domain = clean_email(profile.get("hd"))
    if not profile.get("email_verified") or domain not in current_app.config["ALLOWED_EMAIL_DOMAINS"]:
        flash("Sign in with your Georgetown Google account, not a personal one.", "danger")
        return redirect(url_for("auth_routes.login"))
    return sign_in(profile["email"])


@auth_routes.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("Signed out.", "info")
    return redirect(url_for("auth_routes.login"))
