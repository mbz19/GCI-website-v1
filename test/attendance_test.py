from datetime import date, datetime

import pytest

from app.attendance import below_threshold, build_attendance, clean_netid, member_attendance, parse_check_ins
from app.meetings import held_meetings, parse_meetings
from app.members import parse_members


def meeting(day, status="", code="", time="20:00"):
    return {"ID": day, "Date": day, "Time": time, "Topic": "", "Location": "", "Note": "", "Status": status, "Code": code}


def person(netid, joined=""):
    return {"Email": f"{netid}@georgetown.edu", "Name": netid, "Role": "Member", "Sector": "HC", "Joined": joined}


MEETINGS = parse_meetings([
    meeting("2027-01-20"), meeting("2027-01-27"), meeting("2027-02-03", status="Cancelled"), meeting("2027-02-10"),
])
MEMBERS = parse_members([person("ab123"), person("cd456"), person("ef789", joined="2027-01-25")])
AFTER_TWO = datetime(2027, 2, 4, 12, 0)  # 1/20 and 1/27 were held, 2/3 was cancelled

HEADER = ["Timestamp", "Email Address", "NetID"]
ROWS = [
    HEADER,
    ["1/20/2027 20:05:00", "AB123@georgetown.edu", ""],          # counts
    ["1/20/2027 20:10:00", "", "CD456@georgetown.edu"],          # older row with only a typed NetID: counts
    ["1/27/2027 20:15:00", "cd456@georgetown.edu", ""],          # counts
    ["1/27/2027 20:16:00", "cd456@georgetown.edu", ""],          # double submit
    ["1/27/2027 21:30:00", "ab123@georgetown.edu", ""],          # after 9 pm
    ["1/28/2027 20:15:00", "ab123@georgetown.edu", ""],          # Thursday
    ["2/3/2027 20:15:00", "ab123@georgetown.edu", ""],           # cancelled
    ["1/27/2027 20:20:00", "", ""],                              # nobody
    ["1/27/2027 20:20:00", "zz999@georgetown.edu", ""],          # not a member
    ["10/7/2026 20:20:00", "ab123@georgetown.edu", ""],          # another semester: left out
]


def record_for(netid, rows=ROWS, now=AFTER_TWO, meetings=MEETINGS):
    member = next(m for m in MEMBERS if m["name"] == netid)
    return member_attendance(member, parse_check_ins(rows, meetings, MEMBERS), held_meetings(meetings, now))


def test_clean_netid():
    assert clean_netid(" MBZ19@georgetown.edu ") == "mbz19"


def test_parse_check_ins():
    parsed = parse_check_ins(ROWS, MEETINGS, MEMBERS)
    assert parsed["check_ins"] == {
        ("ab123@georgetown.edu", date(2027, 1, 20)),
        ("cd456@georgetown.edu", date(2027, 1, 20)),
        ("cd456@georgetown.edu", date(2027, 1, 27)),
    }
    assert [r["reason"] for r in parsed["rejected"]] == [
        "Outside 8–9 pm", "Not a meeting day", "Meeting was cancelled", "No email or NetID", "Not on the member list",
    ]


def test_a_typed_netid_cannot_override_the_verified_email():
    rows = [HEADER, ["1/20/2027 20:05:00", "ab123@georgetown.edu", "cd456"]]
    assert parse_check_ins(rows, MEETINGS, MEMBERS)["check_ins"] == {("ab123@georgetown.edu", date(2027, 1, 20))}


def test_member_sees_why_a_check_in_did_not_count():
    record = record_for("ab123")
    assert (record["attended"], record["absences"], record["rate"]) == (1, 1, 0.5)
    assert [(m["status"], m["reason"]) for m in record["marks"]] == [("present", None), ("absent", "Outside 8–9 pm")]


def test_cancelled_and_future_meetings_are_not_absences():
    assert record_for("cd456")["total"] == 2
    assert record_for("cd456")["rate"] == 1.0


def test_meetings_before_joining_do_not_count():
    record = record_for("ef789")
    assert [m["status"] for m in record["marks"]] == ["not_joined", "absent"]
    assert record["total"] == 1


@pytest.mark.parametrize("hour, held", [(19, 0), (20, 0), (21, 1)])
def test_a_meeting_counts_only_once_it_ends(hour, held):
    assert record_for("ab123", now=datetime(2027, 1, 20, hour, 0))["total"] == held


def test_no_rate_before_the_first_meeting():
    record = record_for("ab123", now=datetime(2027, 1, 1))
    assert record["rate"] is None
    assert below_threshold([record], 75) == []


@pytest.mark.parametrize("typed, counts", [("Hoya", True), (" hoya ", True), ("saxa", False), ("", False)])
def test_check_in_code(typed, counts):
    meetings = parse_meetings([meeting("2027-01-20", code="HOYA")])
    rows = [HEADER + ["Code on the screen"], ["1/20/2027 20:05:00", "ab123@georgetown.edu", "", typed]]
    parsed = parse_check_ins(rows, meetings, MEMBERS)
    assert bool(parsed["check_ins"]) == counts
    assert [r["reason"] for r in parsed["rejected"]] == ([] if counts else ["Wrong or missing code"])


def test_window_follows_the_meeting_time():
    meetings = parse_meetings([meeting("2027-01-20", time="19:00")])
    parsed = parse_check_ins(ROWS[:2], meetings, MEMBERS)
    assert parsed["rejected"][0]["reason"] == "Outside 7–8 pm"


def test_board_view():
    data = build_attendance(parse_check_ins(ROWS, MEETINGS, MEMBERS), MEMBERS, MEETINGS, AFTER_TWO)
    assert [r["member"]["name"] for r in data["members"]] == ["ab123", "cd456", "ef789"]  # even with no check-ins
    assert [row["names"] for row in data["by_meeting"]] == [["ab123", "cd456"], ["cd456"]]
    assert [r["member"]["name"] for r in below_threshold(data["members"], 75)] == ["ef789", "ab123"]


def test_a_sheet_with_the_wrong_columns_is_an_error():
    with pytest.raises(ValueError, match="Email Address"):
        parse_check_ins([["Timestamp", "Name"], ["1/20/2027 20:05:00", "x"]], MEETINGS, MEMBERS)
    assert parse_check_ins([[]], MEETINGS, MEMBERS)["check_ins"] == set()  # an empty sheet is fine
