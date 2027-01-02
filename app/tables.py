# app/tables.py
# Simple tables (a header row, then one record per row) for members, GBMs and posts.
# SheetTable keeps them in Google Sheets. MemoryTable has the same methods, for the tests and demo.py.

import threading
import time

CACHE_SECONDS = 60


class Cached:
    """Keeps the result of a slow read for a minute, so a busy GBM doesn't hit Google's read limit."""

    def __init__(self, load, seconds=CACHE_SECONDS):
        self.load = load
        self.seconds = seconds
        self.lock = threading.RLock()
        self.clear()

    def get(self):
        with self.lock:
            if self.expires <= time.monotonic():
                self.value = self.load()
                self.expires = time.monotonic() + self.seconds
            return self.value

    def clear(self):
        self.value, self.expires = None, 0


def _same(a, b):
    return str(a).strip().lower() == str(b).strip().lower()


class SheetTable:
    def __init__(self, open_tab, columns, key):
        self.open_tab = open_tab  # a function, so nothing connects to Google until it's needed
        self.columns = columns
        self.key = key
        self.cache = Cached(self._read)

    def _read(self):
        header, rows = self._fetch()
        return [dict(zip(header, row)) for row in rows if any(cell.strip() for cell in row)]

    def _fetch(self):
        values = self.open_tab().get_all_values()
        header = [cell.strip() for cell in values[0]] if values else []
        missing = [column for column in self.columns if column not in header]
        if missing:
            raise RuntimeError(f"The portal sheet is missing these columns: {', '.join(missing)}. "
                               "Run python -m app.setup_portal.")
        return header, [row + [""] * (len(header) - len(row)) for row in values[1:]]

    def _find(self, key_value):
        """Looks the row up again right before changing it, since people also edit the sheet by hand."""
        header, rows = self._fetch()
        col = header.index(self.key)
        for i, row in enumerate(rows):
            if str(key_value).strip() and _same(row[col], key_value):
                return header, row, i + 2  # row 1 is the header
        raise KeyError(key_value)

    def rows(self):
        return self.cache.get()

    def add(self, record):
        with self.cache.lock:
            header, rows = self._fetch()
            col = header.index(self.key)
            if any(_same(row[col], record[self.key]) for row in rows):
                raise ValueError(f"{record[self.key]} is already in the sheet.")
            # RAW keeps text like "=1+1" as text, so nobody can post a formula into the sheet
            self.open_tab().append_row(
                [record.get(column, "") for column in header],
                value_input_option="RAW", insert_data_option="INSERT_ROWS", table_range="A1",
            )
            self.cache.clear()

    def update(self, key_value, changes):
        with self.cache.lock:
            header, row, number = self._find(key_value)
            new_row = [changes.get(column, cell) for column, cell in zip(header, row)]
            self.open_tab().update([new_row], f"A{number}", raw=True)
            self.cache.clear()

    def delete(self, key_value):
        with self.cache.lock:
            _, _, number = self._find(key_value)
            self.open_tab().delete_rows(number)
            self.cache.clear()


class MemoryTable:
    def __init__(self, columns, key, records=()):
        self.columns = columns
        self.key = key
        self.records = [{column: record.get(column, "") for column in columns} for record in records]

    def _find(self, key_value):
        for record in self.records:
            if str(key_value).strip() and _same(record[self.key], key_value):
                return record
        raise KeyError(key_value)

    def rows(self):
        return [dict(record) for record in self.records]

    def add(self, record):
        if any(_same(r[self.key], record[self.key]) for r in self.records):
            raise ValueError(f"{record[self.key]} is already in the sheet.")
        self.records.append({column: record.get(column, "") for column in self.columns})

    def update(self, key_value, changes):
        self._find(key_value).update(changes)

    def delete(self, key_value):
        self.records.remove(self._find(key_value))


class MemoryData:
    """Stands in for app.sheets.GoogleData without any Google calls."""

    def __init__(self, holdings=(), attendance=(), members=(), meetings=(), posts=()):
        from app import meetings as meetings_module, members as members_module, posts as posts_module, settings
        self.holdings = [list(row) for row in holdings]
        self.attendance = [list(row) for row in attendance]
        self.added_holdings = []
        self.links = {}
        self.members = MemoryTable(members_module.COLUMNS, "Email", members)
        self.meetings = MemoryTable(meetings_module.COLUMNS, "ID", meetings)
        self.posts = MemoryTable(posts_module.COLUMNS, "ID", posts)
        self.board = MemoryTable(settings.BOARD_COLUMNS, "Email")
        self.settings = MemoryTable(settings.COLUMNS, "Setting")
        self.other_sheets = {}  # (sheet ID, gid) -> holdings rows, for switching sheets

    def holdings_location(self):
        from app.settings import holdings_location
        return holdings_location(self.settings.rows()) or ("made-up-holdings", "0")

    def holdings_rows(self):
        return self.other_sheets.get(self.holdings_location(), self.holdings)

    def preview_holdings(self, sheet_id, gid):
        from app.portfolio import build_portfolio
        if (sheet_id, gid) not in self.other_sheets:
            raise ValueError("The app can't open that sheet.")
        return ("Holdings", *build_portfolio(self.other_sheets[sheet_id, gid]))

    def holdings_changed(self):
        pass

    def attendance_rows(self):
        return self.attendance

    def add_holding(self, holding):
        self.added_holdings.append(holding)
        return 42
