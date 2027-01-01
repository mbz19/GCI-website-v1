# web_app/routes/post_routes.py
# Club announcements and market updates: same pages, different permissions (see app/posts.py).

import uuid

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from app.clock import now
from app.posts import ANNOUNCEMENT, UPDATE, can_edit, can_remove, can_write, read_post_form
from web_app.data import get_data, load_posts, report

post_routes = Blueprint("post_routes", __name__, url_prefix="/members")

PAGE_SIZE = 15
SECTION = "/<any(announcements, updates):section>"
KINDS = {"announcements": ANNOUNCEMENT, "updates": UPDATE}
TITLES = {"announcements": "Announcements", "updates": "Market updates"}


@post_routes.app_context_processor
def post_permissions():
    return {"can_write": can_write, "can_edit": can_edit, "can_remove": can_remove}


def to_list(section):
    return redirect(url_for("post_routes.post_list", section=section))


def find_post(section, post_id):
    posts = load_posts(KINDS[section])
    if posts is None:
        abort(503)
    return next((p for p in posts if p["id"] and p["id"] == post_id), None) or abort(404)


def timestamp():
    return now().isoformat(" ", timespec="seconds")


@post_routes.route(SECTION)
def post_list(section):
    posts = load_posts(KINDS[section])
    page = max(request.args.get("page", 1, type=int), 1)
    start = (page - 1) * PAGE_SIZE
    return render_template(
        "posts.html",
        section=section,
        heading=TITLES[section],
        kind=KINDS[section],
        posts=posts[start:start + PAGE_SIZE] if posts is not None else None,
        page=page,
        has_older=posts is not None and len(posts) > start + PAGE_SIZE,
    )


@post_routes.route(f"{SECTION}/new", methods=["GET", "POST"])
def new_post(section):
    kind = KINDS[section]
    if not can_write(g.user, kind):
        abort(403)
    if request.method == "POST":
        row, errors = read_post_form(request.form, kind)
        if not errors:
            try:
                get_data().posts.add({
                    "ID": uuid.uuid4().hex[:12],
                    "Kind": kind,
                    "Author": g.user["name"],
                    "Author email": g.user["email"],
                    "Sector": (g.user["sector"] or "") if kind == UPDATE else "",
                    "Created": timestamp(),
                    **row,
                })
                flash("Posted.", "success")
                return to_list(section)
            except Exception as err:
                report("save the post", err)
        for error in errors:
            flash(error, "danger")
    return render_template("post_form.html", section=section, kind=kind, post=None, form=request.form)


@post_routes.route(f"{SECTION}/<post_id>/edit", methods=["GET", "POST"])
def edit_post(section, post_id):
    kind = KINDS[section]
    post = find_post(section, post_id)
    if not can_edit(g.user, post):
        abort(403)
    form = post
    if request.method == "POST":
        row, errors = read_post_form(request.form, kind)
        if not errors:
            try:
                get_data().posts.update(post_id, {**row, "Edited": timestamp()})
                flash("Saved your changes.", "success")
                return to_list(section)
            except Exception as err:
                report("save the post", err)
        for error in errors:
            flash(error, "danger")
        form = request.form
    return render_template("post_form.html", section=section, kind=kind, post=post, form=form)


@post_routes.route(f"{SECTION}/<post_id>/remove", methods=["POST"])
def remove_post(section, post_id):
    post = find_post(section, post_id)
    if not can_remove(g.user, post):
        abort(403)
    try:
        get_data().posts.delete(post_id)
        flash(f"Removed \"{post['title']}\".", "success")
    except Exception as err:
        report("remove the post", err)
    return to_list(section)
