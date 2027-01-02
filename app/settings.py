# app/settings.py
# What the board can change in Admin: who is on the board, and which sheet holds the holdings.

import re
from urllib.parse import parse_qs, urlsplit

from app.members import BOARD, clean_email, find_member, is_allowed_email

BOARD_COLUMNS = ["Email", "Name", "Added by", "Added"]
COLUMNS = ["Setting", "Value", "Changed by", "Changed"]

HOLDINGS_SHEET = "Holdings sheet"  # its value is the sheet's web address


def sheet_url(sheet_id, gid=None):
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/edit"
    return f"{url}#gid={gid}" if gid else url


def parse_sheet_url(text):
    """(sheet ID, gid) from a Google Sheets web address. Raises ValueError with what to fix."""
    try:
        url = urlsplit(str(text or "").strip())
    except ValueError:
        url = urlsplit("")
    match = re.match(r"^/spreadsheets/(?:u/\d+/)?d/([A-Za-z0-9_-]{20,})(?:/|$)", url.path)
    if url.scheme != "https" or url.hostname != "docs.google.com" or not match or match.group(1) == "e":
        raise ValueError("Paste the sheet's full address, starting with https://docs.google.com/spreadsheets/d/.")
    gid = (parse_qs(url.fragment).get("gid") or parse_qs(url.query).get("gid") or [""])[0]
    if not re.fullmatch(r"[0-9]+", gid):
        raise ValueError("The address has to end in gid= and a number. Open the holdings tab in the sheet, "
                         "then copy the address again.")
    return match.group(1), gid


def holdings_location(rows):
    """The sheet picked on the Holdings sheet page, or None to use the one set on the server.

    An address that can't be read is an error, so the app never quietly goes back to the old sheet.
    """
    for row in rows:
        if row["Setting"].strip().lower() == HOLDINGS_SHEET.lower():
            return parse_sheet_url(row["Value"])
    return None


def parse_board(rows):
    """People added on the Board members page, as {email: name}."""
    return {clean_email(row["Email"]): str(row["Name"]).strip() for row in rows if clean_email(row["Email"])}


def board_people(members, added, fixed):
    """Everyone with board access. "fixed" ones are set on the server and can't be changed in the portal."""
    emails = set(added) | fixed | {m["email"] for m in members if m["role"] == BOARD}
    people = []
    for email in emails:
        member = find_member(members, email)
        people.append({
            "email": email,
            "name": member["name"] if member else added.get(email, ""),
            "on_list": member is not None,
            "fixed": email in fixed,
        })
    return sorted(people, key=lambda p: (p["name"] or p["email"]).lower())


def read_board_form(form, domains):
    """Checks the add/edit board member form. Returns (cells for the sheet, errors)."""
    email = clean_email(form.get("email"))
    name = form.get("name", "").strip()
    errors = []
    if not is_allowed_email(email, domains):
        errors.append("Enter the email they sign in to Google with, ending in @" + " or @".join(domains) + ".")
    if not name or len(name) > 100:
        errors.append("Enter a name, up to 100 characters.")
    return {"Email": email, "Name": name}, errors
