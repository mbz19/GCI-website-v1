"""Members, GBMs and posts: reading the sheet and checking the forms."""
from datetime import datetime

import pytest

from app.meetings import next_meeting, parse_meetings, read_meeting_form, upcoming_meetings
from app.members import find_user, parse_members, read_member_form
from app.posts import can_edit, can_remove, can_write, parse_posts, read_post_form
from app.portfolio import build_portfolio, sector_summary
from app.settings import parse_sheet_url
from app.setup_portal import spring_2027_meetings
from app.tables import MemoryTable
from app.meetings import COLUMNS as MEETING_COLUMNS
from app.posts import COLUMNS as POST_COLUMNS


def member_row(email, role="Member", sector="HC"):
    return {"Email": email, "Name": "", "Role": role, "Sector": sector, "Joined": ""}


def test_members_are_cleaned_up():
    members = parse_members([
        member_row(" AB1@Georgetown.edu ", "Sector Head", "p&nr"), member_row("ab1@georgetown.edu", "Board"),
        member_row("cd2@georgetown.edu", "Bored"), member_row(""),
    ])
    assert [(m["email"], m["role"], m["sector"]) for m in members] == [
        ("ab1@georgetown.edu", "sector_head", "PNR"),  # the first row wins
        ("cd2@georgetown.edu", "member", "HC"),        # an unknown role gets the least access
    ]


def test_board_emails_setting_lets_the_first_board_member_in():
    assert find_user([], "x@georgetown.edu") is None
    assert find_user([], "X@georgetown.edu", {"x@georgetown.edu": ""})["role"] == "board"


@pytest.mark.parametrize("change, message", [
    ({"email": "ab1@gmail.com"}, "ending in @georgetown.edu"),
    ({"email": "@georgetown.edu"}, "ending in @georgetown.edu"),
    ({"name": " "}, "Enter a name"),
    ({"role": "owner"}, "Pick a role"),
    ({"sector": ""}, "Pick a sector"),
    ({"joined": "soon"}, "joined date"),
])
def test_member_form_errors(change, message):
    form = {"email": "ab1@georgetown.edu", "name": "A", "role": "board", "sector": "HC", "joined": "2027-01-20"}
    assert read_member_form(form, ["georgetown.edu"])[1] == []
    _, errors = read_member_form({**form, **change}, ["georgetown.edu"])
    assert len(errors) == 1 and message in errors[0]


def spring():
    return parse_meetings(MemoryTable(MEETING_COLUMNS, "ID", spring_2027_meetings()).rows())


def test_spring_2027_dates():
    meetings = spring()
    assert len(meetings) == 8
    assert all(m["date"].weekday() == 2 and m["window"] == "8–9 pm" for m in meetings)


def test_past_dates_drop_off_and_cancelled_ones_are_skipped_as_next():
    meetings = spring()
    meetings[1]["cancelled"] = True
    now = datetime(2027, 1, 20, 21, 1)
    assert len(upcoming_meetings(meetings, now)) == 7  # the cancelled one still shows
    assert next_meeting(meetings, now)["topic"] == "Sector pitch 1"


def test_hand_typed_dates_and_times():
    rows = MemoryTable(MEETING_COLUMNS, "ID", [
        {"Date": "1/20/2027", "Time": "8:30 PM"}, {"Date": "someday", "Time": "8 PM"},
    ]).rows()
    assert [m["starts"] for m in parse_meetings(rows)] == [datetime(2027, 1, 20, 20, 30)]


@pytest.mark.parametrize("change, message", [
    ({"date": ""}, "Enter a date"),
    ({"date": "2027-01-27"}, "already a meeting"),
    ({"time": "late"}, "Enter a start time"),
    ({"topic": ""}, "Enter a topic"),
    ({"code": "0042"}, "3 to 20 letters"),
])
def test_meeting_form_errors(change, message):
    form = {"date": "2027-05-05", "time": "20:00", "topic": "Extra"}
    assert read_meeting_form(form, spring())[1] == []
    _, errors = read_meeting_form({**form, **change}, spring())
    assert len(errors) == 1 and message in errors[0]


def test_announcements_pinned_first_then_newest():
    rows = MemoryTable(POST_COLUMNS, "ID", [
        {"Kind": "announcement", "Title": "old", "Created": "2027-01-01 10:00:00"},
        {"Kind": "announcement", "Title": "pinned", "Created": "2026-01-01 10:00:00", "Pinned": "Yes"},
        {"Kind": "announcement", "Title": "new", "Created": "2027-01-02 10:00:00"},
        {"Kind": "update", "Title": "other"},
    ]).rows()
    assert [p["title"] for p in parse_posts(rows, "announcement")] == ["pinned", "new", "old"]


def test_post_permissions_match_the_prd():
    member, head, other_head, board = (
        {"role": role, "email": email} for role, email in
        [("member", "m"), ("sector_head", "h"), ("sector_head", "o"), ("board", "b")])
    update = {"kind": "update", "author_email": "h"}
    news = {"kind": "announcement", "author_email": "b"}
    assert [can_write(u, "update") for u in (member, head, board)] == [False, True, False]
    assert [can_write(u, "announcement") for u in (member, head, board)] == [False, False, True]
    assert [can_edit(u, update) for u in (member, head, other_head, board)] == [False, True, False, True]
    assert [can_edit(u, news) for u in (member, head, board)] == [False, False, True]
    assert [can_remove(u, update) for u in (member, head, board)] == [False, False, True]
    # a former sector head can no longer edit old posts
    assert not can_edit({"role": "member", "email": "h"}, update)


def test_post_form():
    row, errors = read_post_form({"title": " T ", "body": "a\r\nb", "pinned": "yes"}, "update")
    assert errors == [] and row == {"Title": "T", "Body": "a\nb"}  # only announcements can be pinned
    assert len(read_post_form({"title": "", "body": "x" * 10001}, "update")[1]) == 2


def test_sector_summary(stocks):
    rows = [row + ["", "", "HC" if i < 2 else ""] for i, row in enumerate(stocks)]
    holdings, summary = build_portfolio(rows)
    mine = sector_summary(holdings, "HC")
    assert mine["count"] == 2
    assert mine["value"] == stocks[0][6] + stocks[1][6]
    assert mine["weight"] == pytest.approx(mine["value"] / summary["total_value"])
    assert sector_summary(holdings, "TMT") is None
    assert sector_summary(holdings, None) is None


SHEET_ID = "1AbCdEfGhIjKlMnOpQrStUvWxYz"


@pytest.mark.parametrize("ending", ["/edit#gid=12", "/edit?gid=12#gid=12", "/edit?gid=12"])
def test_sheet_address(ending):
    assert parse_sheet_url(f" https://docs.google.com/spreadsheets/d/{SHEET_ID}{ending} ") == (SHEET_ID, "12")


@pytest.mark.parametrize("address, message", [
    ("", "full address"),
    ("not an address", "full address"),
    (f"http://docs.google.com/spreadsheets/d/{SHEET_ID}/edit#gid=1", "full address"),
    (f"https://docs.google.com.evil.example/spreadsheets/d/{SHEET_ID}/edit#gid=1", "full address"),
    (f"https://docs.google.com/document/d/{SHEET_ID}/edit#gid=1", "full address"),
    (f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/edit", "gid="),
    (f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/edit#gid=abc", "gid="),
])
def test_bad_sheet_addresses(address, message):
    with pytest.raises(ValueError, match=message):
        parse_sheet_url(address)
