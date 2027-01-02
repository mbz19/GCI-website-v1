import re
from datetime import datetime

import pytest
from authlib.integrations.base_client import OAuthError

from app.portfolio import SORT_KEYS, yahoo_ticker
from app.tables import MemoryData
from web_app import create_app
from web_app.auth import oauth
from web_app.routes.public_routes import PAGES

NOW = datetime(2027, 1, 28, 12, 0)  # after the 1/20 and 1/27 meetings

MEMBER, HEAD, OTHER_HEAD, BOARD = (f"{name}@georgetown.edu" for name in ("member", "head", "other", "board"))


def make_data(stocks):
    def person(email, name, role, sector):
        return {"Email": email, "Name": name, "Role": role, "Sector": sector}

    def meeting(number, day, topic, code=""):
        return {"ID": f"gbm{number}", "Date": day, "Time": "20:00", "Topic": topic, "Code": code}

    holdings = [row + ["", "", "TMT" if i == 0 else "HC"] for i, row in enumerate(stocks)]
    return MemoryData(
        holdings=holdings,
        attendance=[
            ["Timestamp", "Email Address"],
            ["1/20/2027 20:05:00", MEMBER],
            ["1/27/2027 21:05:00", MEMBER],
            ["1/20/2027 20:05:00", "outsider@georgetown.edu"],
        ],
        members=[
            person(MEMBER, "Mia Member", "Member", "TMT"), person(HEAD, "Hal Head", "Sector head", "HC"),
            person(OTHER_HEAD, "Ona Other", "Sector head", "IND"), person(BOARD, "Bo Board", "Board", "FIG"),
        ],
        meetings=[
            meeting(1, "2027-01-20", "Intro"), meeting(2, "2027-01-27", "Board pitch"),
            meeting(3, "2027-02-10", "Sector pitch 1", code="SECRETWORD"),
        ],
        posts=[
            {"ID": "news1", "Kind": "announcement", "Title": "Big news", "Body": "Hello", "Author": "Bo Board",
             "Author email": BOARD, "Created": "2027-01-21 10:00:00"},
            {"ID": "up1", "Kind": "update", "Title": "HC watch", "Body": "See https://example.com/a", "Author": "Hal Head",
             "Author email": HEAD, "Sector": "HC", "Created": "2027-01-22 10:00:00"},
        ],
    )


@pytest.fixture
def data(stocks):
    return make_data(stocks)


@pytest.fixture
def app(data, monkeypatch):
    for module in ("home_routes", "attendance_routes", "meeting_routes", "post_routes", "admin_routes"):
        monkeypatch.setattr(f"web_app.routes.{module}.now", lambda: NOW)
    return create_app(data, {
        "TESTING": True, "SECRET_KEY": "test", "WTF_CSRF_ENABLED": False, "SESSION_COOKIE_SECURE": False,
        "ALLOWED_EMAIL_DOMAINS": {"georgetown.edu"}, "BOARD_EMAILS": set(), "GOOGLE_CLIENT_ID": "id",
        "GOOGLE_CLIENT_SECRET": "secret", "CHECK_IN_FORM_URL": "https://example.com/form",
    })


@pytest.fixture
def sign_in(app):
    def as_person(email):
        client = app.test_client()
        with client.session_transaction() as session:
            session["email"] = email
        return client
    return as_person


def page(client, url, **kwargs):
    response = client.get(url, **kwargs)
    assert response.status_code == 200, url
    return response.get_data(as_text=True)


# --- sign-in ---

def test_every_page_needs_a_sign_in(app):
    """Goes through every route, so a page added later is covered too."""
    client = app.test_client()
    public = {"static", "auth_routes.login", "auth_routes.start_google", "auth_routes.google_callback"}
    checked = 0
    for rule in app.url_map.iter_rules():
        if rule.endpoint in public or rule.endpoint.startswith("public_routes."):
            continue
        url = re.sub(r"<any\(announcements, updates\):section>", "updates", rule.rule)
        url = re.sub(r"<[^>]+>", "x", url)
        for method in rule.methods - {"HEAD", "OPTIONS"}:
            response = client.open(url, method=method)
            assert response.status_code == 302 and response.headers["Location"] == "/login", (method, url)
            checked += 1
    assert checked > 20


@pytest.mark.parametrize("email", [MEMBER, HEAD])
def test_admin_is_board_only(app, sign_in, email):
    client = sign_in(email)
    for rule in app.url_map.iter_rules():
        if rule.rule.startswith("/admin"):
            url = re.sub(r"<[^>]+>", "gbm1", rule.rule)
            for method in rule.methods - {"HEAD", "OPTIONS"}:
                assert client.open(url, method=method).status_code == 403, (method, url)


def google_says(monkeypatch, **profile):
    monkeypatch.setattr(oauth.google, "authorize_access_token", lambda: {"userinfo": profile}, raising=False)


def test_google_sign_in(app, monkeypatch):
    client = app.test_client()
    client.get("/members/holdings?sort=gain")
    google_says(monkeypatch, email="Member@georgetown.edu", email_verified=True, hd="georgetown.edu")
    response = client.get("/login/callback")
    assert response.headers["Location"] == "/members/holdings?sort=gain"  # back to the page they wanted
    assert "Mia Member" in page(client, "/members")


@pytest.mark.parametrize("profile", [
    {"email": MEMBER, "email_verified": True},                            # a personal account using that address
    {"email": MEMBER, "email_verified": True, "hd": "elsewhere.edu"},
    {"email": MEMBER, "email_verified": False, "hd": "georgetown.edu"},
    {},
])
def test_only_georgetown_accounts(app, monkeypatch, profile):
    client = app.test_client()
    google_says(monkeypatch, **profile)
    assert "Georgetown Google account" in page(client, "/login/callback", follow_redirects=True)
    assert client.get("/members").status_code == 302


def test_cancelled_google_sign_in(app, monkeypatch):
    def fail():
        raise OAuthError("access_denied")

    monkeypatch.setattr(oauth.google, "authorize_access_token", fail, raising=False)
    assert "Try again" in page(app.test_client(), "/login/callback", follow_redirects=True)


def test_someone_not_on_the_list_is_told_who_to_contact(app, sign_in):
    response = sign_in("stranger@georgetown.edu").get("/members")
    assert response.status_code == 403
    assert app.config["CONTACT_EMAIL"] in response.get_data(as_text=True)


def test_removing_someone_ends_their_access(sign_in):
    member = sign_in(MEMBER)
    page(member, "/members")
    sign_in(BOARD).post(f"/admin/members/{MEMBER}/remove")
    assert member.get("/members").status_code == 403


def test_nobody_gets_in_if_the_member_list_cannot_be_read(sign_in, data, monkeypatch):
    def fail():
        raise RuntimeError("quota")

    monkeypatch.setattr(data.members, "rows", fail)
    response = sign_in(BOARD).get("/members")
    assert response.status_code == 503
    assert b"quota" not in response.data


@pytest.mark.parametrize("path", ["https://evil.example", "//evil.example", "/\\evil.example", "/\t/evil.example", ""])
def test_sign_in_never_sends_people_to_another_site(app, monkeypatch, path):
    client = app.test_client()
    with client.session_transaction() as session:
        session["next"] = path
    google_says(monkeypatch, email=MEMBER, email_verified=True, hd="georgetown.edu")
    assert client.get("/login/callback").headers["Location"] == "/members"


def test_sign_out(sign_in):
    client = sign_in(MEMBER)
    client.post("/logout")
    assert client.get("/members").status_code == 302


def test_secret_key_is_required(data):
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        create_app(data, {"SECRET_KEY": None})


def test_forms_need_a_csrf_token(app, sign_in, data):
    app.config["WTF_CSRF_ENABLED"] = True
    client = sign_in(BOARD)
    form = {"title": "Hi", "body": "There"}
    assert client.post("/members/announcements/new", data=form).status_code == 400
    token = re.search(r'name="csrf_token" value="([^"]+)"', page(client, "/members/announcements/new")).group(1)
    assert client.post("/members/announcements/new", data={**form, "csrf_token": token}).status_code == 302
    assert len(data.posts.rows()) == 3


# --- public site ---

def test_public_pages_open_without_an_account(app, data, monkeypatch):
    def fail():
        raise AssertionError("a public page read the sheets")

    monkeypatch.setattr(data.members, "rows", fail)
    client = app.test_client()
    for url in ("/", *(f"/{name}" for name in PAGES)):
        html = page(client, url)
        assert 'class="login" href="/members">Login' in html
        assert "contact@georgetowninvest.com" in html
        assert all(src.startswith("https://") for src in re.findall(r'<img[^>]* src="([^"]*)"', html))
        assert 'content="noindex"' not in html


def test_the_login_button_leads_to_the_portal(app, sign_in):
    response = app.test_client().get("/members")
    assert response.headers["Location"] == "/login"
    assert "Portal</a>" in page(sign_in(MEMBER), "/")


def test_menu_headings_open_their_first_page(app):
    for heading, first in (("/about", "/structure"), ("/apply", "/analysts"), ("/publications", "/blog")):
        assert app.test_client().get(heading).headers["Location"] == first


# --- member pages ---

def test_home(sign_in):
    html = page(sign_in(MEMBER), "/members")
    assert "Wednesday, February 10" in html and "Sector pitch 1" in html
    assert "Big news" in html and "HC watch" in html
    assert "1 of 2" in html
    assert "https://example.com/form" in html
    assert "georgetowninvest.com/alumni-book" in html


def test_members_only_see_their_own_attendance(sign_in):
    html = page(sign_in(MEMBER), "/members/attendance?email=" + BOARD)
    assert "Outside 8–9 pm" in html
    assert "outsider" not in html and "Bo Board" not in html


def test_check_in_codes_are_hidden_from_members(sign_in):
    for email in (MEMBER, HEAD):
        for url in ("/members", "/members/meetings", "/members/attendance"):
            assert "SECRETWORD" not in page(sign_in(email), url)
    assert "SECRETWORD" in page(sign_in(BOARD), "/members/meetings")


def test_members_see_holdings_but_not_sells(sign_in, data):
    data.holdings = [row[:11] + [10, 10, row[13]] for row in data.holdings]
    client = sign_in(MEMBER)
    for url in ("/members", "/members/portfolio", "/members/holdings"):
        html = page(client, url)
        assert "past a sell limit" not in html and "Sell suggestions" not in html
    assert "past a sell limit" in page(sign_in(BOARD), "/admin")


def test_holdings_filter_and_highlight(sign_in, stocks):
    client = sign_in(MEMBER)
    html = page(client, "/members/holdings?sort=gain&order=desc&movers=5")
    for row in stocks:
        assert (f"quote/{yahoo_ticker(row[1])}/news" in html) == (abs(row[8]) >= 0.05)
    assert page(client, "/members/holdings").count('<tr class="mine">') == 1
    assert page(client, "/members/holdings?sector=mine").count("/news") == 1


def test_holdings_columns_are_sortable(sign_in):
    client = sign_in(MEMBER)
    html = page(client, "/members/holdings")
    for key in SORT_KEYS:
        assert f"sort={key}&" in html
        assert "▼" in page(client, f"/members/holdings?sort={key}&order=desc")


def test_google_problems_never_look_like_absences(sign_in, data, monkeypatch):
    def fail():
        raise RuntimeError("private detail")

    for name in ("holdings_rows", "attendance_rows"):
        monkeypatch.setattr(data, name, fail)
    for table in (data.meetings, data.posts):
        monkeypatch.setattr(table, "rows", fail)
    for url in ("/members", "/members/attendance", "/members/meetings", "/members/portfolio", "/members/holdings", "/members/updates"):
        html = page(sign_in(MEMBER), url)
        assert "private detail" not in html and "Try again in a minute" in html
        assert "Absent" not in html
    for url in ("/admin", "/admin/portfolio", "/admin/attendance"):
        assert "private detail" in page(sign_in(BOARD), url)


# --- posts ---

def test_sector_head_posts_an_update(sign_in, data):
    client = sign_in(HEAD)
    client.post("/members/updates/new", data={"title": "<b>Rates</b>", "body": "https://example.com/b <script>"})
    post = data.posts.rows()[-1]
    assert (post["Author email"], post["Sector"], post["Kind"]) == (HEAD, "HC", "update")
    html = page(sign_in(MEMBER), "/members/updates")
    assert "&lt;b&gt;Rates" in html and "<script>" not in html.split("<main")[1].split("</main>")[0]
    assert 'href="https://example.com/b"' in html
    assert html.index("Rates") < html.index("HC watch")  # newest first


@pytest.mark.parametrize("email, url, status", [
    (MEMBER, "/members/updates/new", 403), (BOARD, "/members/updates/new", 403), (HEAD, "/members/announcements/new", 403),
    (MEMBER, "/members/updates/up1/edit", 403), (OTHER_HEAD, "/members/updates/up1/edit", 403),
    (HEAD, "/members/updates/up1/edit", 302), (BOARD, "/members/updates/up1/edit", 302),
    (HEAD, "/members/announcements/news1/edit", 403), (BOARD, "/members/announcements/news1/edit", 302),
    (HEAD, "/members/updates/up1/remove", 403), (BOARD, "/members/updates/up1/remove", 302),
    (HEAD, "/members/updates/news1/edit", 404),  # an announcement can't be reached as if it were an update
])
def test_who_can_change_posts(sign_in, data, email, url, status):
    before = data.posts.rows()
    assert sign_in(email).post(url, data={"title": "New", "body": "Text"}).status_code == status
    assert (data.posts.rows() != before) == (status == 302)


# --- board pages ---

def test_board_changes_meetings(sign_in, data):
    board, member = sign_in(BOARD), sign_in(MEMBER)
    board.post("/admin/meetings/new", data={"date": "2027-03-03", "time": "20:00", "topic": "Extra", "location": "Room 1"})
    assert "Extra" in page(member, "/members/meetings")
    board.post("/admin/meetings/gbm2/status", data={"status": "cancel"})
    assert "1 of 1" in page(member, "/members/attendance")  # a cancelled meeting stops being an absence
    board.post("/admin/meetings/gbm2/status", data={"status": "restore"})
    assert "1 of 2" in page(member, "/members/attendance")
    board.post("/admin/meetings/gbm3/edit", data={"date": "2027-02-11", "time": "19:00", "topic": "Moved"})
    assert "Thursday, February 11" in page(member, "/members")


def test_board_sees_everyones_attendance(sign_in):
    html = page(sign_in(BOARD), "/admin/attendance")
    assert all(text in html for text in ("Mia Member", "Hal Head", "outsider@georgetown.edu", "Not on the member list"))
    assert "codes aren&#39;t being checked" in html or "codes aren't being checked" in html
    below = page(sign_in(BOARD), "/admin/attendance?below=40").split("By meeting")[0]
    assert "Hal Head" in below and "Mia Member" not in below


def test_board_manages_members(sign_in, data):
    board = sign_in(BOARD)
    new = {"email": "New@georgetown.edu", "name": "Nia New", "role": "member", "sector": "TMT", "joined": "2027-01-28"}
    assert board.post("/admin/members/new", data=new).status_code == 302
    page(sign_in("new@georgetown.edu"), "/members")
    assert "already on the list" in board.post("/admin/members/new", data=new).get_data(as_text=True)
    board.post("/admin/members/new@georgetown.edu/edit", data={**new, "role": "sector_head"})
    page(sign_in("new@georgetown.edu"), "/members/updates/new")


def test_board_members_cannot_lock_themselves_out(sign_in, data):
    board = sign_in(BOARD)
    board.post(f"/admin/members/{BOARD}/remove")
    form = {"name": "Bo", "role": "member", "sector": "FIG"}
    html = board.post(f"/admin/members/{BOARD}/edit", data=form).get_data(as_text=True)
    assert "can&#39;t change your own role" in html
    page(board, "/admin")


def test_sell_suggestions(sign_in):
    board = sign_in(BOARD)
    html = page(board, "/admin/portfolio?loss=0&gain=")  # sell if below 0% flags every losing stock
    assert "Sell suggestions" in html and "Sell if below" in html
    assert "No sales suggested with these settings." in page(board, "/admin/portfolio?loss=&gain=")
    page(board, "/admin/portfolio?cash=inf")


def test_sell_list_download(sign_in):
    response = sign_in(BOARD).get("/admin/portfolio/sell-list.csv?loss=0&gain=0")
    assert response.mimetype == "text/csv"
    assert "gci-sell-list-2027-01-28.csv" in response.headers["Content-Disposition"]
    assert len(response.get_data(as_text=True).splitlines()) == 1 + 6  # every test stock is either down or up


GOOD_HOLDING = {"symbol": "NASDAQ:NVDA", "qty": "5", "cost_per_share": "120", "sell_below": "20", "sector": "TMT"}


def test_add_holding(sign_in, data):
    board = sign_in(BOARD)
    html = board.post("/admin/holdings/new", data=GOOD_HOLDING, follow_redirects=True).get_data(as_text=True)
    assert "Added NASDAQ:NVDA to row 42" in html
    assert (data.added_holdings[0]["sell_below"], data.added_holdings[0]["sector"]) == (20, "TMT")

    html = board.post("/admin/holdings/new", data={**GOOD_HOLDING, "qty": "0"}).get_data(as_text=True)
    assert "Shares must be a number above 0." in html
    assert 'value="NASDAQ:NVDA"' in html  # what was typed stays in the form
    assert len(data.added_holdings) == 1


def test_demo_runs():
    from demo import create_demo
    client = create_demo().test_client()
    assert "Demo sign-in" in page(client, "/login")


# --- board members and the holdings sheet ---

NEW_SHEET = ("1AbCdEfGhIjKlMnOpQrStUvWxYz", "12")
NEW_URL = f"https://docs.google.com/spreadsheets/d/{NEW_SHEET[0]}/edit#gid={NEW_SHEET[1]}"


def post_page(client, url, form):
    return client.post(url, data=form, follow_redirects=True).get_data(as_text=True)


NEW = {"email": " New@Georgetown.edu ", "name": "Nia New"}


def test_add_edit_and_remove_a_board_member(sign_in, data):
    board, new = sign_in(BOARD), sign_in("new@georgetown.edu")
    assert "Saved Nia New" in post_page(board, "/admin/board/new", NEW)
    assert "Nia New" in page(new, "/admin")
    assert data.board.rows()[0]["Added by"] == BOARD
    assert "already on the board" in post_page(board, "/admin/board/new", NEW)

    changed = {"email": "newer@georgetown.edu", "name": "Nia Newer"}
    assert "Nia Newer" in post_page(board, "/admin/board/new@georgetown.edu/edit", changed)
    assert new.get("/admin").status_code == 403  # the old email stops working
    newer = sign_in("newer@georgetown.edu")
    page(newer, "/admin")
    post_page(board, "/admin/board/newer@georgetown.edu/remove", {})
    assert newer.get("/admin").status_code == 403


def test_removing_board_access_keeps_a_member_on_the_list(sign_in, data):
    data.members.update(MEMBER, {"Role": "Board"})
    post_page(sign_in(MEMBER), f"/admin/board/{BOARD}/remove", {})
    assert sign_in(BOARD).get("/admin").status_code == 403
    page(sign_in(BOARD), "/members")


@pytest.mark.parametrize("change", [
    {"email": "new@gmail.com"}, {"email": ""}, {"email": "@georgetown.edu"}, {"email": "a b@georgetown.edu"}, {"name": " "},
])
def test_board_form_errors(sign_in, data, change):
    assert "alert-danger" in post_page(sign_in(BOARD), "/admin/board/new", {**NEW, **change})
    assert data.board.rows() == []


def test_board_access_that_cannot_be_removed_here(app, sign_in):
    app.config["BOARD_EMAILS"] = {"fixed@georgetown.edu"}
    board = sign_in(BOARD)
    assert "Set on the server" in page(board, "/admin/board")
    assert "BOARD_EMAILS" in post_page(board, "/admin/board/fixed@georgetown.edu/remove", {})
    post_page(board, f"/admin/board/{BOARD}/remove", {})  # yourself
    page(board, "/admin")
    page(sign_in("fixed@georgetown.edu"), "/admin")


def test_added_board_members_cannot_change_their_own_email(sign_in, data):
    post_page(sign_in(BOARD), "/admin/board/new", NEW)
    new = sign_in("new@georgetown.edu")
    html = post_page(new, "/admin/board/new@georgetown.edu/edit", {"email": "typo@georgetown.edu", "name": "Nia"})
    assert "lose access" in html
    page(new, "/admin")


def test_board_members_on_the_member_list_are_edited_there(sign_in):
    response = sign_in(BOARD).get(f"/admin/board/{BOARD}/edit")
    assert response.headers["Location"].endswith(f"/admin/members/{BOARD}/edit")


def test_removing_a_member_also_ends_added_board_access(sign_in):
    board = sign_in(BOARD)
    post_page(board, "/admin/board/new", {"email": MEMBER, "name": "Mia"})
    page(sign_in(MEMBER), "/admin")
    post_page(board, f"/admin/members/{MEMBER}/remove", {})
    assert sign_in(MEMBER).get("/admin").status_code == 403


def test_nobody_gets_in_if_board_emails_cannot_be_read(sign_in, data, monkeypatch):
    def fail():
        raise RuntimeError("quota")

    monkeypatch.setattr(data.board, "rows", fail)
    assert sign_in(BOARD).get("/admin").status_code == 503


def test_switching_the_holdings_sheet(sign_in, data, stocks):
    data.other_sheets[NEW_SHEET] = [["New Co", "NYSE:NEWCO", 1, 10, "", 20]]
    board, member = sign_in(BOARD), sign_in(MEMBER)
    preview = post_page(board, "/admin/holdings-sheet", {"url": NEW_URL})
    assert "NEWCO" in preview and "Nothing has changed yet" in preview
    assert "NEWCO" not in page(member, "/members/holdings")

    assert "new sheet" in post_page(board, "/admin/holdings-sheet", {"url": NEW_URL, "confirm": "yes"})
    assert "NEWCO" in page(member, "/members/holdings")
    assert BOARD in page(board, "/admin/holdings-sheet")
    post_page(board, "/admin/holdings-sheet", {"url": NEW_URL, "confirm": "yes"})
    assert len(data.settings.rows()) == 1  # changed in place, not added twice

    post_page(board, "/admin/holdings-sheet/reset", {})
    assert "NEWCO" not in page(member, "/members/holdings")


def test_a_sheet_the_app_cannot_open_is_not_saved(sign_in, data):
    html = post_page(sign_in(BOARD), "/admin/holdings-sheet", {"url": NEW_URL, "confirm": "yes"})
    assert "can&#39;t open that sheet" in html
    assert data.settings.rows() == []


def test_an_empty_sheet_gets_a_warning(sign_in, data):
    data.other_sheets[NEW_SHEET] = []
    assert "found no holdings" in post_page(sign_in(BOARD), "/admin/holdings-sheet", {"url": NEW_URL})


def test_a_damaged_sheet_setting_is_shown_not_ignored(sign_in, data):
    data.settings.add({"Setting": "Holdings sheet", "Value": "oops"})
    board = sign_in(BOARD)
    assert "setting can't be read" in page(board, "/admin/holdings-sheet")
    assert "Couldn&#39;t load holdings" in page(board, "/members/holdings")
