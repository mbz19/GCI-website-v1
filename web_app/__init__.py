# web_app/__init__.py

import os

from dotenv import load_dotenv
from flask import Flask, g, render_template
from flask.helpers import get_debug_flag
from flask_wtf.csrf import CSRFError, CSRFProtect
from werkzeug.middleware.proxy_fix import ProxyFix

from app import public_content
from app.meetings import format_time
from app.members import ROLES, clean_email
from app.portfolio import to_usd, to_pct
from app.sectors import SECTORS
from app.sheets import GoogleData
from web_app.auth import auth_routes, oauth
from web_app.routes.admin_routes import admin_routes
from web_app.routes.attendance_routes import attendance_routes
from web_app.routes.home_routes import home_routes
from web_app.routes.meeting_routes import meeting_routes
from web_app.routes.portfolio_routes import portfolio_routes
from web_app.routes.post_routes import post_routes
from web_app.routes.public_routes import public_routes

load_dotenv()

csrf = CSRFProtect()


def split_setting(name, default=""):
    """A comma-separated setting, like BOARD_EMAILS, as a set of lowercase words."""
    return {clean_email(part) for part in os.getenv(name, default).split(",") if part.strip()}


def long_date(value):
    return f"{value:%a, %b} {value.day}, {value.year}" if value else ""


def create_app(data=None, config=None):
    """data replaces the Google Sheets (the tests and demo.py pass fake data)."""
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.getenv("SECRET_KEY"),
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=not get_debug_flag(),  # https only, except with flask run --debug
        PERMANENT_SESSION_LIFETIME=14 * 24 * 60 * 60,
        WTF_CSRF_TIME_LIMIT=None,                    # a form stays good as long as the sign-in does
        MAX_CONTENT_LENGTH=256 * 1024,
        GOOGLE_CLIENT_ID=os.getenv("GOOGLE_CLIENT_ID"),
        GOOGLE_CLIENT_SECRET=os.getenv("GOOGLE_CLIENT_SECRET"),
        ALLOWED_EMAIL_DOMAINS=split_setting("ALLOWED_EMAIL_DOMAINS", "georgetown.edu"),
        BOARD_EMAILS=split_setting("BOARD_EMAILS"),
        CONTACT_EMAIL=os.getenv("CONTACT_EMAIL", "coo@georgetowninvest.com"),
        CHECK_IN_FORM_URL=os.getenv("CHECK_IN_FORM_URL", ""),
    )
    app.config.update(config or {})
    if not app.config["SECRET_KEY"]:
        # the sign-in cookie is signed with this, so a guessable default would let anyone in as board
        raise RuntimeError("SECRET_KEY isn't set. Add a long random string to .env (see the README).")

    # the host (such as Render) handles https and passes the original scheme along
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=0, x_proto=1, x_host=0)
    app.extensions["gci_data"] = data if data is not None else GoogleData()
    csrf.init_app(app)
    oauth.init_app(app)

    app.jinja_env.filters["usd"] = to_usd
    app.jinja_env.filters["pct"] = to_pct
    app.jinja_env.filters["long_date"] = long_date
    app.jinja_env.filters["clock"] = format_time

    @app.context_processor
    def inject_common():
        return {
            "user": g.get("user"),
            "roles": ROLES,
            "sectors": SECTORS,
            "member_links": public_content.MEMBER_LINKS,
            "site": public_content,
            "check_in_url": app.config["CHECK_IN_FORM_URL"],
            "contact_email": app.config["CONTACT_EMAIL"],
        }

    @app.after_request
    def protect_pages(response):
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "same-origin"
        if response.mimetype in ("text/html", "text/csv"):
            response.headers["Cache-Control"] = "no-store"  # member data shouldn't stay on a shared computer
        return response

    def error_page(status, title, message):
        return render_template("message.html", title=title, message=message), status

    app.register_error_handler(403, lambda err: error_page(
        403, "You don't have access to this page", "Ask a board member if you think you should."))
    app.register_error_handler(404, lambda err: error_page(
        404, "Page not found", "It may have been moved or removed."))
    app.register_error_handler(CSRFError, lambda err: error_page(
        400, "That form expired", "Go back, refresh the page and try again."))

    for blueprint in (public_routes, auth_routes, home_routes, portfolio_routes, attendance_routes,
                      meeting_routes, post_routes, admin_routes):
        app.register_blueprint(blueprint)
    return app
