# app/meetings.py
# General body meetings (GBMs). This one list feeds the upcoming dates and decides what counts for attendance.

from datetime import datetime, time, timedelta

from app.clock import parse_date, parse_time

COLUMNS = ["ID", "Date", "Time", "Topic", "Location", "Note", "Status", "Code"]

DEFAULT_START = time(20, 0)            # 8:00 pm
MEETING_LENGTH = timedelta(hours=1)    # check-ins count from the start until an hour later
CANCELLED = "Cancelled"


def format_time(value):
    hour = value.hour % 12 or 12
    minutes = f":{value.minute:02d}" if value.minute else ""
    return f"{hour}{minutes} {'am' if value.hour < 12 else 'pm'}"


def format_window(meeting):
    """8–9 pm, or 11:30 am–12:30 pm."""
    start, end = format_time(meeting["starts"]), format_time(meeting["ends"])
    if start[-2:] == end[-2:]:
        start = start[:-3]
    return f"{start}–{end}"


def parse_meeting(row):
    day = parse_date(row["Date"])
    if day is None:
        return None
    starts = datetime.combine(day, parse_time(row["Time"]) or DEFAULT_START)
    meeting = {
        "id": str(row["ID"]).strip(),
        "date": day,
        "starts": starts,
        "ends": starts + MEETING_LENGTH,
        "topic": str(row["Topic"]).strip() or "General body meeting",
        "location": str(row["Location"]).strip(),
        "note": str(row["Note"]).strip(),
        "cancelled": str(row["Status"]).strip().lower() in ("cancelled", "canceled"),
        "code": str(row["Code"]).strip(),
    }
    meeting["window"] = format_window(meeting)
    return meeting


def parse_meetings(rows):
    return sorted((m for m in map(parse_meeting, rows) if m), key=lambda m: m["starts"])


def upcoming_meetings(meetings, now):
    """Meetings that haven't finished, soonest first. Cancelled ones stay, so members see the change."""
    return [m for m in meetings if m["ends"] > now]


def next_meeting(meetings, now):
    return next((m for m in upcoming_meetings(meetings, now) if not m["cancelled"]), None)


def held_meetings(meetings, now):
    """Meetings that took place: not cancelled, and already over."""
    return [m for m in meetings if not m["cancelled"] and m["ends"] <= now]


def read_meeting_form(form, meetings, editing_id=None):
    """Checks the add/edit GBM form. Returns (row for the sheet, errors)."""
    day = parse_date(form.get("date"))
    start = parse_time(form.get("time"))
    topic = form.get("topic", "").strip()
    location = form.get("location", "").strip()
    note = form.get("note", "").strip()
    code = form.get("code", "").strip()

    errors = []
    if day is None:
        errors.append("Enter a date.")
    elif any(m["date"] == day and m["id"] != editing_id for m in meetings):
        errors.append("There's already a meeting on that date. Change that one instead.")
    if start is None:
        errors.append("Enter a start time.")
    if not topic:
        errors.append("Enter a topic.")
    if max(len(topic), len(location)) > 150 or len(note) > 500:
        errors.append("Topic and location can have up to 150 characters, and the note up to 500.")
    # letters only: a sheet would turn a code like 0042 into the number 42
    if code and not (code.isalpha() and 3 <= len(code) <= 20):
        errors.append("The check-in code must be 3 to 20 letters, with no numbers or spaces.")

    row = {
        "Date": day.isoformat() if day else "",
        "Time": start.strftime("%H:%M") if start else "",
        "Topic": topic,
        "Location": location,
        "Note": note,
        "Code": code,
    }
    return row, errors
