# web_app/routes/attendance_routes.py
# A member's own record. The board's view of everyone is in admin_routes.py.

from flask import Blueprint, g, render_template

from app.attendance import member_attendance
from app.clock import now
from app.meetings import held_meetings
from app.members import find_member
from web_app.data import load_check_ins, load_meetings

attendance_routes = Blueprint("attendance_routes", __name__, url_prefix="/members")


@attendance_routes.route("/attendance")
def my_attendance():
    """Always the signed-in person's record: no setting in the URL can pick someone else."""
    member = find_member(g.members, g.user["email"])
    record = None
    if member:
        meetings = load_meetings()
        parsed = load_check_ins(meetings)
        if parsed is not None:
            record = member_attendance(member, parsed, held_meetings(meetings, now()))
    return render_template("my_attendance.html", record=record, on_list=member is not None)
