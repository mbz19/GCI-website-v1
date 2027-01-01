# web_app/routes/public_routes.py
# The public website. These are the only pages, besides sign-in, that open without an account.
# Nothing here reads the sheets, so members' data can't end up on a public page.

from flask import Blueprint, redirect, render_template, url_for

from app import public_content

public_routes = Blueprint("public_routes", __name__)

# addresses from the Squarespace site, so old links and search results keep working
OLD_PATHS = {
    "structure": "about", "values": "about",
    "training-program": "training", "advanced-training": "training",
    "analysts": "apply", "investors": "apply",
}


@public_routes.context_processor
def content():
    return {"site": public_content}


@public_routes.route("/")
def home():
    return render_template("public/home.html")


@public_routes.route("/<any(about, team, training, apply, publications):page>")
def show(page):
    return render_template(f"public/{page}.html")


@public_routes.route(f"/<any({', '.join(repr(path) for path in OLD_PATHS)}):path>")
def old_path(path):
    return redirect(url_for("public_routes.show", page=OLD_PATHS[path]), 301)
