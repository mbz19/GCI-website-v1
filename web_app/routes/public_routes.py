# web_app/routes/public_routes.py
# The public website. These are the only pages, besides sign-in, that open without an account.
# Nothing here reads the sheets, so members' data can't end up on a public page.

from flask import Blueprint, redirect, render_template, url_for

from app import public_content

public_routes = Blueprint("public_routes", __name__)

PAGES = ("structure", "values", "team", "training-program", "advanced-training", "analysts", "investors", "blog")
# menu headings on georgetowninvest.com have an address too, which opens the first page under them
HEADINGS = {"about": "structure", "training": "training-program", "apply": "analysts", "publications": "blog"}


def any_of(paths):
    return f"any({', '.join(repr(path) for path in paths)})"


@public_routes.context_processor
def content():
    return {"site": public_content}


@public_routes.route("/")
def home():
    return render_template("public/home.html")


@public_routes.route(f"/<{any_of(PAGES)}:page>")
def show(page):
    return render_template(f"public/{page}.html")


@public_routes.route(f"/<{any_of(HEADINGS)}:heading>")
def heading(heading):
    return redirect(url_for("public_routes.show", page=HEADINGS[heading]))
