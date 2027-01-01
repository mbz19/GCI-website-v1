# app/attendance.py
# Turns check-in form responses into attendance. Only GBMs on the meeting list count.

from datetime import datetime

from app.meetings import held_meetings
from app.members import clean_email

PRESENT = "present"
ABSENT = "absent"
NOT_JOINED = "not_joined"  # held before this member joined, so it doesn't count either way


def clean_netid(value):
    return str(value).split("@")[0].strip().lower()


def parse_timestamp(value):
    try:
        return datetime.strptime(str(value).strip(), "%m/%d/%Y %H:%M:%S")
    except ValueError:
        return None


def _column(header, matches):
    return next((i for i, title in enumerate(header) if matches(str(title).strip().lower())), None)


def has_code_question(rows):
    return bool(rows) and _column(rows[0], lambda title: "code" in title.split()) is not None


def parse_check_ins(rows, meetings, members):
    """Sorts form responses into check-ins that count and ones that don't, with the reason.

    "Email Address" is the column Google adds when a form collects verified emails. A typed NetID
    is only used for rows without one (from before the form collected emails), so nobody can
    check in as someone else.
    """
    parsed = {"check_ins": set(), "rejected": []}
    if not rows or not rows[0] or not meetings:
        return parsed

    header = rows[0]
    time_col = _column(header, lambda title: "timestamp" in title)
    email_col = _column(header, lambda title: title == "email address")
    netid_col = _column(header, lambda title: "netid" in title)
    code_col = _column(header, lambda title: "code" in title.split())
    if time_col is None or (email_col is None and netid_col is None):
        raise ValueError("The check-in sheet needs a Timestamp column and an Email Address or NetID column.")

    by_date = {m["date"]: m for m in meetings}
    first, last = min(by_date), max(by_date)
    emails = {m["email"] for m in members}
    email_by_netid = {clean_netid(email): email for email in emails}

    for row in rows[1:]:
        row = list(row) + [""] * (len(header) - len(row))
        submitted = parse_timestamp(row[time_col])
        if submitted is not None and not first <= submitted.date() <= last:
            continue  # another semester

        typed_email = clean_email(row[email_col]) if email_col is not None else ""
        netid = clean_netid(row[netid_col]) if netid_col is not None else ""
        email = typed_email or email_by_netid.get(netid, "")
        meeting = by_date.get(submitted.date()) if submitted else None

        if not email and not netid:
            reason = "No email or NetID"
        elif email not in emails:
            reason = "Not on the member list"
        elif submitted is None:
            reason = "Unreadable timestamp"
        elif meeting is None:
            reason = "Not a meeting day"
        elif meeting["cancelled"]:
            reason = "Meeting was cancelled"
        elif not meeting["starts"] <= submitted <= meeting["ends"]:
            reason = f"Outside {meeting['window']}"
        elif (code_col is not None and meeting["code"]
              and str(row[code_col]).strip().lower() != meeting["code"].lower()):
            reason = "Wrong or missing code"
        else:
            parsed["check_ins"].add((email, submitted.date()))
            continue

        parsed["rejected"].append({
            "who": email or netid or "N/A",
            "email": email,
            "date": submitted.date() if submitted else None,
            "timestamp": str(row[time_col]),
            "reason": reason,
        })
    return parsed


def member_attendance(member, parsed, held):
    """One person's record: a mark for each meeting held, and the totals."""
    reasons = {r["date"]: r["reason"] for r in parsed["rejected"] if r["email"] == member["email"]}
    marks = []
    for meeting in held:
        reason = None
        if (member["joined"] and meeting["date"] < member["joined"]):
            status = NOT_JOINED
        elif (member["email"], meeting["date"]) in parsed["check_ins"]:
            status = PRESENT
        else:
            status = ABSENT
            reason = reasons.get(meeting["date"])
        marks.append({"meeting": meeting, "status": status, "reason": reason})

    attended = sum(mark["status"] == PRESENT for mark in marks)
    total = sum(mark["status"] != NOT_JOINED for mark in marks)
    return {
        "member": member,
        "marks": marks,
        "attended": attended,
        "absences": total - attended,
        "total": total,
        "rate": attended / total if total else None,
        "rejected": [r for r in parsed["rejected"] if r["email"] == member["email"]],
    }


def build_attendance(parsed, members, meetings, now):
    """Everyone's record, for the board."""
    held = held_meetings(meetings, now)
    names = {m["email"]: m["name"] for m in members}
    return {
        "meetings": held,
        "members": [member_attendance(m, parsed, held) for m in members],
        "by_meeting": [
            {"meeting": m, "names": sorted(names[email] for email, day in parsed["check_ins"] if day == m["date"])}
            for m in held
        ],
        "rejected": parsed["rejected"],
    }


def below_threshold(records, threshold_pct):
    """Members under a rate, lowest first. Someone with no meetings yet has no rate, so they're left out."""
    limit = threshold_pct / 100
    return sorted((r for r in records if r["rate"] is not None and r["rate"] < limit), key=lambda r: r["rate"])
