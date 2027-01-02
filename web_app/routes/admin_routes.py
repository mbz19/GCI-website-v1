# web_app/routes/admin_routes.py
# The board's side: sell alerts and suggestions, everyone's attendance, the member list and new holdings.

from flask import (
    Blueprint, Response, abort, current_app, flash, g, redirect, render_template, request, url_for,
)

from app.attendance import below_threshold, build_attendance, has_code_question
from app.clock import now, parse_date
from app.meetings import next_meeting
from app.members import BOARD, MEMBER, ROLES, clean_email, find_member, read_member_form
from app.new_holding import read_form
from app.portfolio import to_number
from app.settings import HOLDINGS_SHEET, board_people, parse_sheet_url, read_board_form, sheet_url
from app.suggestions import (
    sell_suggestions, sell_alerts, suggestions_csv, DEFAULT_LOSS_PCT, DEFAULT_GAIN_PCT,
)
from web_app.auth import board_required
from web_app.data import get_data, load_check_ins, load_meetings, load_portfolio, report
from web_app.routes.portfolio_routes import top_and_bottom

admin_routes = Blueprint("admin_routes", __name__, url_prefix="/admin")


@admin_routes.route("")
@board_required
def admin_home():
    holdings, summary = load_portfolio()
    return render_template(
        "admin.html",
        summary=summary,
        alerts=sell_alerts(holdings or []),
        no_sector=[h for h in holdings or [] if not h["sector"]],
        next_gbm=next_meeting(load_meetings() or [], now()),
        member_count=len(g.members),
        links=get_data().links,
    )


# --- portfolio ---

def read_number(name, default):
    """Missing from the URL -> default. Left blank or not a number -> None (rule off)."""
    text = request.args.get(name)
    if text is None:
        return default
    number = to_number(text)
    return number if number is not None and number >= 0 else None


def read_settings():
    return {
        "loss": read_number("loss", DEFAULT_LOSS_PCT),
        "gain": read_number("gain", DEFAULT_GAIN_PCT),
        "cash": read_number("cash", None),
    }


@admin_routes.route("/portfolio")
@board_required
def dashboard():
    holdings, summary = load_portfolio()
    settings = read_settings()
    sales, sell_summary = sell_suggestions(holdings or [], settings["loss"], settings["gain"], settings["cash"])
    gainers, losers = top_and_bottom(holdings or [])
    return render_template(
        "admin_portfolio.html",
        summary=summary,
        alerts=sell_alerts(holdings or []),
        top_gainers=gainers,
        top_losers=losers,
        settings=settings,
        sales=sales,
        sell_summary=sell_summary,
    )


@admin_routes.route("/portfolio/sell-list.csv")
@board_required
def sell_list_csv():
    holdings, _ = load_portfolio()
    if holdings is None:
        return redirect(url_for("admin_routes.dashboard", **request.args))
    settings = read_settings()
    sales, _ = sell_suggestions(holdings, settings["loss"], settings["gain"], settings["cash"])
    filename = f"gci-sell-list-{now().date().isoformat()}.csv"
    return Response(
        suggestions_csv(sales),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@admin_routes.route("/holdings/new", methods=["GET", "POST"])
@board_required
def new_holding():
    """Form for adding a stock to the holdings sheet, with its sell limits and sector."""
    if request.method == "POST":
        holding, errors = read_form(request.form)
        if not errors:
            try:
                row_number = get_data().add_holding(holding)
                flash(f"Added {holding['symbol']} to row {row_number} of the holdings sheet.", "success")
                return redirect(url_for("portfolio_routes.holdings_list"))
            except Exception as err:
                report(f"add {holding['symbol']}", err)
        for error in errors:
            flash(error, "danger")
    return render_template("add_holding.html", form=request.form)


# --- attendance ---

def read_date(name):
    """Reads ?start=2026-10-07 style dates from the URL. Blank means no limit."""
    text = request.args.get(name, "").strip()
    day = parse_date(text)
    if text and day is None:
        flash(f"Could not read the {name} date \"{text}\", so it was ignored.", "warning")
    return day


@admin_routes.route("/attendance")
@board_required
def attendance():
    below = request.args.get("below", type=float)  # ?below=75 → members under 75%
    start, end = read_date("start"), read_date("end")
    if start and end and end < start:
        flash("The end date was before the start date, so they were swapped.", "warning")
        start, end = end, start

    meetings = load_meetings()
    if meetings is not None:
        meetings = [m for m in meetings
                    if (start is None or m["date"] >= start) and (end is None or m["date"] <= end)]
    parsed = load_check_ins(meetings)
    data = build_attendance(parsed, g.members, meetings, now()) if parsed is not None else None
    records = data["members"] if data else []
    if below is not None:
        records = below_threshold(records, below)
    codes_ignored = bool(
        data and any(m["code"] for m in meetings) and not has_code_question(get_data().attendance_rows()))
    return render_template(
        "admin_attendance.html",
        data=data, records=records, below=below, start=start, end=end, codes_ignored=codes_ignored,
    )


# --- member list ---

def to_members():
    return redirect(url_for("admin_routes.member_list"))


@admin_routes.route("/members")
@board_required
def member_list():
    return render_template("members.html", members=g.members, links=get_data().links)


@admin_routes.route("/members/new", methods=["GET", "POST"])
@admin_routes.route("/members/<email>/edit", methods=["GET", "POST"])
@board_required
def edit_member(email=None):
    member = None
    if email:
        member = find_member(g.members, email) or abort(404)
    form = member or {"joined": now().date(), "role": "member"}

    if request.method == "POST":
        form = request.form.to_dict()
        if member:
            form["email"] = member["email"]  # the email is who they are, so it can't be edited
        domains = current_app.config["ALLOWED_EMAIL_DOMAINS"]
        if member:
            domains = domains | {member["email"].partition("@")[2]}
        row, errors = read_member_form(form, sorted(domains))
        if member and member["email"] == g.user["email"] and form.get("role") != member["role"]:
            errors.append("You can't change your own role. Ask another board member.")
        if not member and find_member(g.members, row["Email"]):
            errors.append("That person is already on the list.")
        if not errors:
            try:
                if member:
                    get_data().members.update(member["email"], row)
                else:
                    get_data().members.add(row)
                flash(f"Saved {row['Name']}.", "success")
                if form.get("role") != BOARD and row["Email"] in set(g.added_board) | current_app.config["BOARD_EMAILS"]:
                    flash("They still have board access. Remove it on the Board members page.", "warning")
                return to_members()
            except Exception as err:
                report("save the member", err)
        for error in errors:
            flash(error, "danger")
    return render_template("member_form.html", member=member, form=form)


@admin_routes.route("/members/<email>/remove", methods=["POST"])
@board_required
def remove_member(email):
    member = find_member(g.members, email) or abort(404)
    if clean_email(email) == g.user["email"]:
        flash("You can't remove yourself. Ask another board member.", "danger")
        return to_members()
    try:
        if member["email"] in g.added_board:
            get_data().board.delete(member["email"])
        get_data().members.delete(member["email"])
        if member["email"] in current_app.config["BOARD_EMAILS"]:
            flash(f"Removed {member['name']} from the list, but BOARD_EMAILS on the server still lets them in.", "warning")
        else:
            flash(f"Removed {member['name']}. They can't open the portal any more.", "success")
    except Exception as err:
        report("remove the member", err)
    return to_members()


# --- board members ---

def change_record():
    return {"by": g.user["email"], "at": now().isoformat(" ", timespec="seconds")}


def current_board():
    return board_people(g.members, g.added_board, current_app.config["BOARD_EMAILS"])


def to_board():
    return redirect(url_for("admin_routes.board_list"))


@admin_routes.route("/board")
@board_required
def board_list():
    return render_template("board.html", people=current_board())


@admin_routes.route("/board/new", methods=["GET", "POST"])
@admin_routes.route("/board/<email>/edit", methods=["GET", "POST"])
@board_required
def edit_board_member(email=None):
    """People on the member list are edited there, so this is for board accounts that aren't on it."""
    email = clean_email(email)
    if email and find_member(g.members, email):
        return redirect(url_for("admin_routes.edit_member", email=email))
    if email and email not in g.added_board:
        abort(404)
    form = {"email": email, "name": g.added_board.get(email, "")}
    domains = sorted(current_app.config["ALLOWED_EMAIL_DOMAINS"])

    if request.method == "POST":
        form = request.form
        row, errors = read_board_form(form, domains)
        if row["Email"] != email and any(p["email"] == row["Email"] for p in current_board()):
            errors.append("That person is already on the board.")
        if email == g.user["email"] and row["Email"] != email:
            errors.append("You can't change your own email, since you'd lose access. Ask another board member.")
        if not errors:
            change = change_record()
            row.update({"Added by": change["by"], "Added": change["at"]})
            try:
                if email:
                    get_data().board.update(email, row)
                else:
                    get_data().board.add(row)
                flash(f"Saved {row['Name']}. They have board access.", "success")
                return to_board()
            except Exception as err:
                report("save the board member", err)
        for error in errors:
            flash(error, "danger")
    return render_template("board_form.html", editing=bool(email), form=form, domain=domains[0])


@admin_routes.route("/board/<email>/remove", methods=["POST"])
@board_required
def remove_board_member(email):
    """Ends someone's board access wherever it came from. They stay on the member list as a member."""
    email = clean_email(email)
    member = find_member(g.members, email)
    if email == g.user["email"]:
        flash("You can't remove yourself from the board. Ask another board member.", "danger")
    elif email in current_app.config["BOARD_EMAILS"]:
        flash(f"{email} is set on the server, in BOARD_EMAILS. Remove it there.", "danger")
    elif email not in g.added_board and not (member and member["role"] == BOARD):
        abort(404)
    else:
        try:
            if member and member["role"] == BOARD:
                get_data().members.update(email, {"Role": ROLES[MEMBER]})
            if email in g.added_board:
                get_data().board.delete(email)
            flash(f"{email} no longer has board access."
                  + (" They're still on the member list." if member else ""), "success")
        except Exception as err:
            report("remove the board member", err)
    return to_board()


# --- holdings sheet ---

def to_holdings_sheet():
    return redirect(url_for("admin_routes.holdings_sheet"))


@admin_routes.route("/holdings-sheet")
@board_required
def holdings_sheet():
    saved, current_url, problem = None, None, None
    try:
        rows = get_data().settings.rows()
        saved = next((r for r in rows if r["Setting"].strip().lower() == HOLDINGS_SHEET.lower()), None)
        current_url = sheet_url(*get_data().holdings_location())
    except Exception as err:
        problem = str(err)
    return render_template("holdings_sheet.html", current_url=current_url, saved=saved, problem=problem)


@admin_routes.route("/holdings-sheet", methods=["POST"])
@board_required
def change_holdings_sheet():
    """Shows what's in the new sheet first, and switches only once the board confirms."""
    try:
        sheet_id, gid = parse_sheet_url(request.form.get("url"))
        tab_name, holdings, summary = get_data().preview_holdings(sheet_id, gid)
    except ValueError as err:
        flash(str(err), "danger")
        return to_holdings_sheet()
    except Exception as err:
        report("open that sheet", err)
        return to_holdings_sheet()

    url = sheet_url(sheet_id, gid)
    if request.form.get("confirm") != "yes":
        return render_template("holdings_preview.html", url=url, tab_name=tab_name, holdings=holdings, summary=summary)
    save_holdings_sheet(url)
    return to_holdings_sheet()


@admin_routes.route("/holdings-sheet/reset", methods=["POST"])
@board_required
def reset_holdings_sheet():
    save_holdings_sheet(None)
    return to_holdings_sheet()


def save_holdings_sheet(url):
    """url=None goes back to the sheet set on the server."""
    table, change = get_data().settings, change_record()
    row = {"Setting": HOLDINGS_SHEET, "Value": url, "Changed by": change["by"], "Changed": change["at"]}
    try:
        try:
            if url:
                table.update(HOLDINGS_SHEET, row)
            else:
                table.delete(HOLDINGS_SHEET)
        except KeyError:  # nothing was saved before
            if url:
                table.add(row)
        get_data().holdings_changed()
        flash("The portfolio now comes from the new sheet." if url
              else "The portfolio now comes from the sheet set on the server.", "success")
    except Exception as err:
        report("change the holdings sheet", err)
