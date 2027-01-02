# app/members.py
# The member list: who can sign in, and what they can do.

from app.clock import parse_date
from app.sectors import SECTORS, clean_sector

COLUMNS = ["Email", "Name", "Role", "Sector", "Joined"]

MEMBER = "member"
SECTOR_HEAD = "sector_head"
BOARD = "board"
ROLES = {MEMBER: "Member", SECTOR_HEAD: "Sector head", BOARD: "Board"}


def clean_email(value):
    return str(value or "").strip().lower()


def clean_role(value):
    """Anything unrecognized gets the least access."""
    role = str(value or "").strip().lower().replace(" ", "_")
    return role if role in ROLES else MEMBER


def parse_member(row):
    email = clean_email(row["Email"])
    if not email:
        return None
    return {
        "email": email,
        "name": str(row["Name"]).strip() or email.split("@")[0],
        "role": clean_role(row["Role"]),
        "sector": clean_sector(row["Sector"]),
        "joined": parse_date(row["Joined"]),
    }


def parse_members(rows):
    """Everyone on the list, A-Z by name. If an email is listed twice, the first row wins."""
    members = {}
    for row in rows:
        member = parse_member(row)
        if member:
            members.setdefault(member["email"], member)
    return sorted(members.values(), key=lambda m: m["name"].lower())


def find_member(members, email):
    return next((m for m in members if m["email"] == clean_email(email)), None)


def find_user(members, email, board=None):
    """The signed-in person, or None if they have no access.

    board ({email: name}, from the BOARD_EMAILS setting and the Board members page) always count as board, so the first board
    member can get in while the list is still empty.
    """
    email = clean_email(email)
    member = find_member(members, email)
    if email in (board or {}):
        if member:
            return {**member, "role": BOARD}
        return {"email": email, "name": board[email] or email.split("@")[0], "role": BOARD, "sector": None, "joined": None}
    return member


def is_allowed_email(email, domains):
    local, _, domain = email.partition("@")
    return bool(local) and domain in domains and not any(ch.isspace() for ch in email)


def read_member_form(form, domains):
    """Checks the add/edit member form. Returns (row for the sheet, errors)."""
    email = clean_email(form.get("email"))
    name = form.get("name", "").strip()
    role = form.get("role", "")
    sector = form.get("sector", "")
    joined_text = form.get("joined", "").strip()
    joined = parse_date(joined_text)

    errors = []
    if not is_allowed_email(email, domains):
        errors.append("Enter the email they sign in to Google with, ending in @" + " or @".join(domains) + ".")
    if not name or len(name) > 100:
        errors.append("Enter a name, up to 100 characters.")
    if role not in ROLES:
        errors.append("Pick a role from the list.")
    if sector not in SECTORS:
        errors.append("Pick a sector from the list.")
    if joined_text and joined is None:
        errors.append("The joined date couldn't be read.")

    row = {
        "Email": email,
        "Name": name,
        "Role": ROLES.get(role, ""),
        "Sector": sector,
        "Joined": joined.isoformat() if joined else "",
    }
    return row, errors
