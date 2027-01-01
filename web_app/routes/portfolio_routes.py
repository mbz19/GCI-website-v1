# web_app/routes/portfolio_routes.py
# The members' view of the portfolio. Sell alerts and suggestions are in admin_routes.py.

from flask import Blueprint, g, render_template, request

from app.portfolio import big_movers, build_portfolio, sector_summary, sort_holdings
from web_app.data import load_portfolio

portfolio_routes = Blueprint("portfolio_routes", __name__, url_prefix="/members")


def top_and_bottom(holdings, count=5):
    by_gain = sort_holdings(holdings, "gain", descending=True)
    return ([h for h in by_gain if h["gain"] > 0][:count],
            [h for h in reversed(by_gain) if h["gain"] < 0][:count])


@portfolio_routes.route("/portfolio")
def portfolio():
    holdings, summary = load_portfolio()
    gainers, losers = top_and_bottom(holdings or [])
    return render_template(
        "portfolio.html",
        summary=summary,
        my_sector=sector_summary(holdings or [], g.user["sector"]),
        top_gainers=gainers,
        top_losers=losers,
    )


@portfolio_routes.route("/holdings")
def holdings_list():
    sort_by = request.args.get("sort", "value")
    order = request.args.get("order", "desc")
    movers = request.args.get("movers", type=float)  # ?movers=5 → weekly move of ±5% or more
    mine = request.args.get("sector") == "mine"      # ?sector=mine → only the member's sector

    holdings, summary = load_portfolio()
    if holdings is None:
        holdings, summary = build_portfolio([])
    if movers is not None:
        holdings = big_movers(holdings, movers)
    if mine:
        holdings = [h for h in holdings if h["sector"] and h["sector"] == g.user["sector"]]

    return render_template(
        "holdings.html",
        holdings=sort_holdings(holdings, sort_by, descending=(order == "desc")),
        summary=summary,
        sort_by=sort_by,
        order=order,
        movers=movers,
        mine=mine,
    )
