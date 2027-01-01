# web_app/routes/home_routes.py

from flask import Blueprint, g, render_template

from app.attendance import member_attendance
from app.clock import now
from app.meetings import held_meetings, next_meeting
from app.members import find_member
from app.portfolio import sector_summary
from app.posts import ANNOUNCEMENT, UPDATE
from web_app.data import load_check_ins, load_meetings, load_portfolio, load_posts

home_routes = Blueprint("home_routes", __name__, url_prefix="/members")


def semester_track(meetings, attendance, following, current):
    """This semester's GBMs in order, each with a status for the strip at the top of the home page."""
    def semester(day):
        return day.year, day.month >= 7

    marks = {mark["meeting"]["id"]: mark["status"] for mark in attendance["marks"]} if attendance else {}
    shown = semester(following["date"] if following else current.date())
    track = []
    for meeting in meetings:
        if semester(meeting["date"]) != shown:
            continue
        if meeting["cancelled"]:
            status = "cancelled"
        elif meeting is following:
            status = "next"
        elif meeting["ends"] > current:
            status = "upcoming"
        else:
            status = marks.get(meeting["id"], "held")
        track.append({"meeting": meeting, "status": status})
    return track


@home_routes.route("")
def home():
    """What a member sees first: the next GBM, club news, their attendance and the portfolio."""
    current = now()
    meetings = load_meetings()
    holdings, summary = load_portfolio()
    announcements = load_posts(ANNOUNCEMENT)
    updates = load_posts(UPDATE) if announcements is not None else None  # same sheet, so one warning is enough

    member = find_member(g.members, g.user["email"])
    parsed = load_check_ins(meetings) if member else None
    attendance = member_attendance(member, parsed, held_meetings(meetings, current)) if parsed else None

    following = next_meeting(meetings or [], current)
    return render_template(
        "home.html",
        meetings=meetings,
        next_gbm=following,
        in_progress=bool(following and following["starts"] <= current),
        track=semester_track(meetings or [], attendance, following, current),
        announcements=announcements,
        updates=updates,
        attendance=attendance,
        on_list=member is not None,
        summary=summary,
        my_sector=sector_summary(holdings or [], g.user["sector"]),
    )
