# app/sheets.py
# The only file that talks to Google Sheets. It signs in as the club's service account, so every
# sheet can stay private and shared only with that account.

import os

import gspread
from dotenv import load_dotenv

from app import meetings, members, posts
from app.new_holding import FIRST_ROW, insert_row_number, sheet_row
from app.tables import Cached, SheetTable

load_dotenv()

TIMEOUT_SECONDS = 15

# the tabs of the portal spreadsheet: name, columns, and the column that identifies a row
PORTAL_TABS = {
    "Members": (members.COLUMNS, "Email"),
    "GBMs": (meetings.COLUMNS, "ID"),
    "Posts": (posts.COLUMNS, "ID"),
}


def sheet_url(sheet_id, gid=None):
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/edit"
    return f"{url}#gid={gid}" if gid else url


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

    def _tab_by_gid(self, prefix):
        """The tab set by, for example, HOLDINGS_SHEET_ID and HOLDINGS_GID."""
        return self._tab(prefix, lambda: self.client().open_by_key(
            setting(f"{prefix}_SHEET_ID")).get_worksheet_by_id(int(setting(f"{prefix}_GID"))))

    def _portal_table(self, name):
        def open_tab():
            return self._tab(name, lambda: self.client().open_by_key(setting("PORTAL_SHEET_ID")).worksheet(name))

        columns, key = PORTAL_TABS[name]
        return SheetTable(open_tab, columns, key)

    def _read(self, tab, cells):
        return tab.get(
            cells,
            value_render_option="UNFORMATTED_VALUE",      # 1394.72 instead of "$1,394.72"
            date_time_render_option="FORMATTED_STRING",   # "11/29/2026" instead of a serial number
        )

    def _read_holdings(self):
        # B to L: the holding, M and N: its sell limits, O: its sector
        return self._read(self._tab_by_gid("HOLDINGS"), "B10:O")

    def _read_attendance(self):
        return self._read(self._tab_by_gid("ATTENDANCE"), "A:Z")

    def holdings_rows(self):
        return self._holdings.get()

    def attendance_rows(self):
        return self._attendance.get()

    def add_holding(self, holding):
        with self._holdings.lock:
            row_number = insert_holding(holding, self._tab_by_gid("HOLDINGS"))
            self._holdings.clear()
        return row_number

    @property
    def links(self):
        """Links to the sheets, for the Admin page."""
        found = {}
        for name, prefix in (("holdings", "HOLDINGS"), ("attendance", "ATTENDANCE"), ("portal", "PORTAL")):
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
