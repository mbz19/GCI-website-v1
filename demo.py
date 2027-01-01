# demo.py
# Try the site and portal on your own computer with made-up data: no Google account, sheets or .env needed.
#
#     python demo.py      then open http://127.0.0.1:5050
#
# The sign-in page lets you pick a role instead of using Google. The real app never loads this file.
# Nothing is saved: everything resets when you stop it.

from datetime import timedelta

from flask import redirect, render_template_string, request, session, url_for

from app.clock import now
from app.tables import MemoryData
from web_app import create_app
from web_app.auth import sign_in

PICKER = """
{% extends "bootstrap_5_layout.html" %}
{% block content %}
<div class="sign-in">
  <span class="mark mark-large mb-4">GCI</span>
  <h1>Demo sign-in</h1>
  <p class="quiet">Made-up people and numbers. Pick who to sign in as.</p>
  <form method="post" class="d-grid gap-2">
    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
    {% for email, label in people %}
    <button class="btn btn-primary" name="email" value="{{ email }}">{{ label }}</button>
    {% endfor %}
  </form>
</div>
{% endblock %}
"""
PEOPLE = [
    ("member@georgetown.edu", "Member"),
    ("head@georgetown.edu", "Sector head"),
    ("board@georgetown.edu", "Board"),
    ("stranger@georgetown.edu", "Someone not on the list"),
]


# to try switching sheets, paste https://docs.google.com/spreadsheets/d/demo-holdings-sheet-two/edit#gid=7
# on the Holdings sheet page in Admin
OTHER_SHEET = ("demo-holdings-sheet-two", "7")


def demo_data():
    today = now().date()
    # Wednesdays around today: some already held, some still to come
    last = today - timedelta(days=(today.weekday() - 2) % 7 or 7)
    days = [last + timedelta(weeks=i) for i in range(-3, 6)]
    topics = ["Intro", "Board pitch", "Sector pitch 1", "Sector pitch 2", "Sector pitch 3",
              "Sector pitch 4", "Sector pitch 5", "Sector pitch 6", "Final pitch"]
    meetings = [
        {"ID": f"gbm{i}", "Date": day.isoformat(), "Time": "20:00", "Topic": topic, "Location": "Demo Hall 101"}
        for i, (day, topic) in enumerate(zip(days, topics))
    ]
    meetings[6]["Status"] = "Cancelled"

    def member(email, name, role, sector, joined):
        return {"Email": f"{email}@georgetown.edu", "Name": name, "Role": role, "Sector": sector,
                "Joined": joined.isoformat()}

    members = [
        member("member", "Demo Member", "Member", "TMT", days[0]),
        member("head", "Demo Sector Head", "Sector head", "HC", days[0]),
        member("board", "Demo Board Member", "Board", "E&R", days[0]),
        member("newcomer", "Demo Newcomer", "Member", "IND", days[2]),
    ]

    def check_in(email, day, clock="20:05:00"):
        return [f"{day.month}/{day.day}/{day.year} {clock}", f"{email}@georgetown.edu"]

    attendance = [["Timestamp", "Email Address"]]
    attendance += [check_in("member", days[0]), check_in("member", days[1]), check_in("member", days[2], "21:12:00"),
                   check_in("member", days[3])]
    attendance += [check_in("board", day) for day in days[:4]]
    attendance += [check_in("head", days[1]), check_in("newcomer", days[3]), check_in("visitor", days[3])]

    def holding(name, symbol, qty, cost, price, weekly, pe, below, above, sector):
        return [name, symbol, qty, cost, "", price, "", "", weekly, "", pe, below, above, sector]

    holdings = [
        holding("Demo Software", "NASDAQ:DEMA", 20, 150, 243, 0.031, 34, 20, 50, "TMT"),
        holding("Demo Chips", "NASDAQ:DEMB", 12, 310, 288, -0.062, 41, 20, 50, "TMT"),
        holding("Demo Pharma", "NYSE:DEMC", 30, 95, 71, -0.018, 15, 20, "", "HC"),
        holding("Demo Rail", "NYSE:DEMD", 15, 180, 214, 0.009, 19, "", "", "IND"),
        holding("Demo Grocers", "NYSE:DEME", 40, 52, 61, 0.004, 22, 25, 60, "C&R"),
        holding("Demo Energy", "NYSE:DEMF", 25, 88, 102, 0.054, 11, "", "", "PNR"),
        holding("Demo Index Fund", "NYSEARCA:DEMG", 10, 400, 455, 0.012, "", "", "", ""),
    ]

    def post(number, kind, title, body, author, email, days_ago, sector="", pinned=""):
        created = (now() - timedelta(days=days_ago)).isoformat(" ", timespec="seconds")
        return {"ID": f"post{number}", "Kind": kind, "Title": title, "Body": body, "Author": author,
                "Author email": f"{email}@georgetown.edu", "Sector": sector, "Created": created, "Pinned": pinned}

    posts = [
        post(1, "announcement", "Welcome back", "The first GBM is an intro session. Bring a friend.",
             "Demo Board Member", "board", 2),
        post(2, "announcement", "Check in at every GBM",
             "Use the check-in form between 8 and 9 pm.\nLate check-ins don't count.",
             "Demo Board Member", "board", 9, pinned="Yes"),
        post(3, "update", "What the sector is watching", "A made-up market update with a link: https://example.com/article",
             "Demo Sector Head", "head", 1, sector="HC"),
    ]
    data = MemoryData(holdings, attendance, members, meetings, posts)
    data.other_sheets[OTHER_SHEET] = holdings[:3]
    return data


def create_demo():
    app = create_app(demo_data(), {
        "SECRET_KEY": "demo-only", "SESSION_COOKIE_SECURE": False, "BOARD_EMAILS": set(),
        "CHECK_IN_FORM_URL": "https://example.com/check-in",
    })

    def pick_person():
        if request.method == "POST" and request.form.get("email") in dict(PEOPLE):
            return sign_in(request.form["email"])
        if session.get("email"):
            return redirect(url_for("home_routes.home"))
        return render_template_string(PICKER, people=PEOPLE)

    app.add_url_rule("/login", "auth_routes.login", methods=["POST"])
    app.view_functions["auth_routes.login"] = pick_person
    return app


if __name__ == "__main__":
    create_demo().run(host="127.0.0.1", port=5050)  # only reachable from this computer
