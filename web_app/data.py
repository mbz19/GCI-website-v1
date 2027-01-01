# web_app/data.py
# How the routes reach the sheets.

import logging

from flask import current_app, flash, g

from app.attendance import parse_check_ins
from app.meetings import parse_meetings
from app.members import BOARD
from app.portfolio import build_portfolio
from app.posts import parse_posts

log = logging.getLogger(__name__)


def get_data():
    return current_app.extensions["gci_data"]


def report(action, err):
    """Logs a Google problem and tells the person. Only the board sees the technical part."""
    log.error("Couldn't %s", action, exc_info=err)
    detail = f": {err}" if g.user["role"] == BOARD else " right now. Try again in a minute."
    flash(f"Couldn't {action}{detail}", "danger")


def load_portfolio():
    """(holdings, summary), or (None, None) if the sheet can't be read."""
    try:
        return build_portfolio(get_data().holdings_rows())
    except Exception as err:
        report("load holdings", err)
        return None, None


def load_meetings():
    """The GBM list, or None if it can't be read, so that never looks like "no meetings"."""
    try:
        return parse_meetings(get_data().meetings.rows())
    except Exception as err:
        report("load the GBM dates", err)
        return None


def load_posts(kind):
    try:
        return parse_posts(get_data().posts.rows(), kind)
    except Exception as err:
        report("load posts", err)
        return None


def load_check_ins(meetings):
    """Parsed check-ins, or None if they can't be read, so that never looks like absences."""
    if meetings is None:
        return None
    try:
        return parse_check_ins(get_data().attendance_rows(), meetings, g.members)
    except Exception as err:
        report("load attendance", err)
        return None
