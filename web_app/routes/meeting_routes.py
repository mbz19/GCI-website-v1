# web_app/routes/meeting_routes.py
# GBM dates: everyone views them, the board adds, changes and cancels them.

import uuid

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from app.clock import now
from app.meetings import CANCELLED, read_meeting_form, upcoming_meetings
from web_app.auth import board_required
from web_app.data import get_data, load_meetings, report

meeting_routes = Blueprint("meeting_routes", __name__)


def to_list():
    return redirect(url_for("meeting_routes.meeting_list"))


def find_meeting(meetings, meeting_id):
    return next((m for m in meetings if m["id"] and m["id"] == meeting_id), None) or abort(404)


@meeting_routes.route("/members/meetings")
def meeting_list():
    meetings = load_meetings()
    current = now()
    upcoming = upcoming_meetings(meetings or [], current)
    past = [m for m in reversed(meetings or []) if m["ends"] <= current]
    return render_template("meetings.html", meetings=meetings, upcoming=upcoming, past=past)


@meeting_routes.route("/admin/meetings/new", methods=["GET", "POST"])
@meeting_routes.route("/admin/meetings/<meeting_id>/edit", methods=["GET", "POST"])
@board_required
def edit_meeting(meeting_id=None):
    meetings = load_meetings()
    if meetings is None:
        return to_list()
    meeting = find_meeting(meetings, meeting_id) if meeting_id else None

    if request.method == "POST":
        row, errors = read_meeting_form(request.form, meetings, meeting_id)
        if not errors:
            try:
                if meeting:
                    get_data().meetings.update(meeting_id, row)
                else:
                    get_data().meetings.add({"ID": uuid.uuid4().hex[:12], **row})
                flash("Saved the meeting.", "success")
                return to_list()
            except Exception as err:
                report("save the meeting", err)
        for error in errors:
            flash(error, "danger")
        form = request.form
    elif meeting:
        form = {**meeting, "date": meeting["date"].isoformat(), "time": meeting["starts"].strftime("%H:%M")}
    else:
        form = {"time": "20:00"}
    return render_template("meeting_form.html", meeting=meeting, form=form)


@meeting_routes.route("/admin/meetings/<meeting_id>/status", methods=["POST"])
@board_required
def set_status(meeting_id):
    """Cancels a meeting, or puts a cancelled one back on."""
    cancel = request.form.get("status") == "cancel"
    meetings = load_meetings()
    if meetings is None:
        return to_list()
    find_meeting(meetings, meeting_id)
    try:
        get_data().meetings.update(meeting_id, {"Status": CANCELLED if cancel else ""})
        flash("Cancelled the meeting." if cancel else "The meeting is back on.", "success")
    except Exception as err:
        report("change the meeting", err)
    return to_list()
