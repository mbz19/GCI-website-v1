# app/posts.py
# Club announcements and market updates. Both are posts in the same sheet; "Kind" tells them apart.

from datetime import datetime

from app.members import BOARD, SECTOR_HEAD, clean_email
from app.sectors import clean_sector

COLUMNS = ["ID", "Kind", "Title", "Body", "Author", "Author email", "Sector", "Created", "Edited", "Pinned"]

ANNOUNCEMENT = "announcement"
UPDATE = "update"

MAX_TITLE = 150
MAX_BODY = 10000


def _timestamp(value):
    try:
        return datetime.fromisoformat(str(value).strip())
    except ValueError:
        return None


def parse_post(row):
    if not str(row["Title"]).strip():
        return None
    return {
        "id": str(row["ID"]).strip(),
        "kind": str(row["Kind"]).strip().lower(),
        "title": str(row["Title"]).strip(),
        "body": str(row["Body"]),
        "author": str(row["Author"]).strip(),
        "author_email": clean_email(row["Author email"]),
        "sector": clean_sector(row["Sector"]),
        "created": _timestamp(row["Created"]),
        "edited": _timestamp(row["Edited"]),
        "pinned": str(row["Pinned"]).strip().lower() in ("yes", "true"),
    }


def parse_posts(rows, kind):
    """Posts of one kind, newest first, with pinned announcements on top."""
    posts = [p for p in map(parse_post, rows) if p and p["kind"] == kind]
    posts.sort(key=lambda p: p["created"] or datetime.min, reverse=True)
    if kind == ANNOUNCEMENT:
        posts.sort(key=lambda p: not p["pinned"])  # keeps newest first within each group
    return posts


def can_write(user, kind):
    """The board writes announcements; sector heads write market updates."""
    return user["role"] == (BOARD if kind == ANNOUNCEMENT else SECTOR_HEAD)


def can_edit(user, post):
    if user["role"] == BOARD:
        return True
    return can_write(user, post["kind"]) and post["author_email"] == user["email"]


def can_remove(user, post):
    return user["role"] == BOARD


def read_post_form(form, kind):
    """Checks the post form. Returns (the cells it sets, errors)."""
    title = form.get("title", "").strip()
    body = form.get("body", "").replace("\r\n", "\n").strip()

    errors = []
    if not title or len(title) > MAX_TITLE:
        errors.append(f"Enter a title, up to {MAX_TITLE} characters.")
    if not body or len(body) > MAX_BODY:
        errors.append(f"Write something in the body, up to {MAX_BODY:,} characters.")

    row = {"Title": title, "Body": body}
    if kind == ANNOUNCEMENT:
        row["Pinned"] = "Yes" if form.get("pinned") else ""
    return row, errors
