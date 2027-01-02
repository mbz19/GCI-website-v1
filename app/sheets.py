# app/sheets.py
# The only file that talks to Google Sheets. It signs in as the club's service account, so every
# sheet can stay private and shared only with that account.

import logging
import os

import gspread
from dotenv import load_dotenv

from app import meetings, members, posts, settings
from app.new_holding import FIRST_ROW, insert_row_number, sheet_row
from app.portfolio import build_portfolio
from app.settings import sheet_url
from app.tables import Cached, SheetTable

load_dotenv()

log = logging.getLogger(__name__)

TIMEOUT_SECONDS = 15
HOLDINGS_CELLS = "B10:O"  # B to L: the holding, M and N: its sell limits, O: its sector

# the tabs of the portal spreadsheet: name, columns, and the column that identifies a row
PORTAL_TABS = {
    "Members": (members.COLUMNS, "Email"),
    "GBMs": (meetings.COLUMNS, "ID"),
    "Posts": (posts.COLUMNS, "ID"),
    "Board": (settings.BOARD_COLUMNS, "Email"),
    "Settings": (settings.COLUMNS, "Setting"),
}
# added the first time they're needed, so portals set up before these existed keep working
OPTIONAL_TABS = {"Board", "Settings"}


def setting(name):
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"{name} isn't set. See the README setup steps.")
    return value


def insert_holding(holding, tab):
    """Inserts a new holding (from new_holding.read_form) into the sheet. Returns its row number."""
    symbols = tab.col_values(3)[FIRST_ROW - 1:]  # column C, from row 10 down
    row_number = insert_row_number(symbols, holding["symbol"])
    tab.insert_row(
        sheet_row(row_number, holding),
        index=row_number,
        value_input_option="USER_ENTERED",  # so the formulas work, as if typed into the sheet
        inherit_from_before=True,           # copy the $ and % formatting from the row above
    )
    return row_number


class GoogleData:
    """Everything the portal reads and writes. Nothing connects to Google until the first read."""

    def __init__(self):
        self._client = None
        self._tabs = {}
        self._holdings = Cached(self._read_holdings)
        self._attendance = Cached(self._read_attendance)
        self.members = self._portal_table("Members")
        self.meetings = self._portal_table("GBMs")
        self.posts = self._portal_table("Posts")
        self.board = self._portal_table("Board")
        self.settings = self._portal_table("Settings")

    def client(self):
        if self._client is None:
            client = gspread.service_account(
                filename=os.getenv("GOOGLE_CREDENTIALS_FILE", "google-credentials.json"),
                scopes=["https://www.googleapis.com/auth/spreadsheets"],  # sheets only, not the rest of Drive
            )
            client.set_timeout(TIMEOUT_SECONDS)
            self._client = client
        return self._client

    def _tab(self, name, find):
        if name not in self._tabs:
            self._tabs[name] = find()
        return self._tabs[name]

    def _tab_by_gid(self, sheet_id, gid):
        return self._tab((sheet_id, gid), lambda: self.client().open_by_key(sheet_id).get_worksheet_by_id(int(gid)))

    def holdings_location(self):
        """(sheet ID, gid): the sheet picked on the Holdings sheet page, or else the one set on the server."""
        picked = settings.holdings_location(self.settings.rows())
        return picked or (setting("HOLDINGS_SHEET_ID"), setting("HOLDINGS_GID"))

    def _holdings_tab(self):
        return self._tab_by_gid(*self.holdings_location())

    def _portal_table(self, name):
        columns, key = PORTAL_TABS[name]

        def find():
            spreadsheet = self.client().open_by_key(setting("PORTAL_SHEET_ID"))
            try:
                return spreadsheet.worksheet(name)
            except gspread.WorksheetNotFound:
                if name not in OPTIONAL_TABS:
                    raise
            tab = spreadsheet.add_worksheet(title=name, rows=100, cols=len(columns))
            tab.update([columns], "A1", raw=True)
            return tab

        def open_tab():
            return self._tab(name, find)

        return SheetTable(open_tab, columns, key)

    def _read(self, tab, cells):
        return tab.get(
            cells,
            value_render_option="UNFORMATTED_VALUE",      # 1394.72 instead of "$1,394.72"
            date_time_render_option="FORMATTED_STRING",   # "11/29/2026" instead of a serial number
        )

    def _read_holdings(self):
        return self._read(self._holdings_tab(), HOLDINGS_CELLS)

    def _read_attendance(self):
        return self._read(self._tab_by_gid(setting("ATTENDANCE_SHEET_ID"), setting("ATTENDANCE_GID")), "A:Z")

    def holdings_rows(self):
        return self._holdings.get()

    def attendance_rows(self):
        return self._attendance.get()

    def add_holding(self, holding):
        with self._holdings.lock:
            row_number = insert_holding(holding, self._holdings_tab())
            self._holdings.clear()
        return row_number

    def preview_holdings(self, sheet_id, gid):
        """Reads a sheet before the board switches to it. Returns (tab name, holdings, summary)."""
        try:
            self._tabs.pop((sheet_id, gid), None)  # look again, in case it was just shared or renamed
            tab = self._tab_by_gid(sheet_id, gid)
            return (tab.title, *build_portfolio(self._read(tab, HOLDINGS_CELLS)))
        except gspread.WorksheetNotFound:
            raise ValueError("That sheet has no tab with that gid. Open the holdings tab and copy the address again.")
        except (gspread.SpreadsheetNotFound, PermissionError):
            raise ValueError(f"The app can't open that sheet. Share it with {self.account_email()} as an Editor, "
                             "then try again.")

    def account_email(self):
        return getattr(self.client().http_client.auth, "service_account_email", "the service account")

    def holdings_changed(self):
        self._holdings.clear()

    @property
    def links(self):
        """Links to the sheets, for the Admin page."""
        found = {}
        try:
            found["holdings"] = sheet_url(*self.holdings_location())
        except Exception:  # the page still works without the link
            log.warning("Couldn't find the holdings sheet", exc_info=True)
        for name, prefix in (("attendance", "ATTENDANCE"), ("portal", "PORTAL")):
            sheet_id = os.getenv(f"{prefix}_SHEET_ID")
            if sheet_id:
                found[name] = sheet_url(sheet_id, os.getenv(f"{prefix}_GID"))
        return found


if __name__ == "__main__":
    data = GoogleData()
    print("Holdings:", len(data.holdings_rows()), "rows")
    print("Check-ins:", len(data.attendance_rows()), "rows")
    print("Members:", len(data.members.rows()))
    print("GBMs:", len(data.meetings.rows()))
    print("Posts:", len(data.posts.rows()))
