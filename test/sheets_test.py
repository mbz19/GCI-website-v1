import pytest

from app.setup_portal import set_up
from app.sheets import GoogleData
from app.tables import Cached, SheetTable


class FakeTab:
    """Acts like a gspread worksheet, including row numbers that start at 1."""

    def __init__(self, title="", values=()):
        self.title = title
        self.values = [list(row) for row in values]
        self.reads = 0

    def get_all_values(self):
        self.reads += 1
        width = max((len(row) for row in self.values), default=0)
        return [[str(cell) for cell in row] + [""] * (width - len(row)) for row in self.values]

    def append_row(self, values, value_input_option, insert_data_option, table_range):
        assert value_input_option == "RAW"  # so a post can't put a formula in the sheet
        self.values.append(values)

    def update(self, values, cell, raw):
        assert raw is True
        start = int(cell[1:]) - 1
        self.values[start:start + len(values)] = values

    def delete_rows(self, number):
        del self.values[number - 1]


@pytest.fixture
def tab():
    # someone reordered the columns and added one of their own
    return FakeTab(values=[["Name", "Email", "Extra"], ["A", "a@x", "keep"], ["", "", ""], ["B", "b@x", ""]])


@pytest.fixture
def table(tab):
    return SheetTable(lambda: tab, ["Email", "Name"], "Email")


def test_reads_are_cached(tab, table):
    assert [row["Email"] for row in table.rows()] == ["a@x", "b@x"]
    table.rows()
    assert tab.reads == 1


def test_update_changes_only_its_row_and_columns(tab, table):
    table.update("A@X", {"Name": "New"})
    assert tab.values[1] == ["New", "a@x", "keep"]
    assert tab.values[3] == ["B", "b@x", ""]
    assert table.rows()[0]["Name"] == "New"  # the cache was cleared


def test_delete_counts_blank_rows(tab, table):
    table.delete("b@x")
    assert [row["Email"] for row in table.rows()] == ["a@x"]


def test_add(tab, table):
    table.add({"Email": "c@x", "Name": "=1+1"})
    assert tab.values[-1] == ["=1+1", "c@x", ""]
    with pytest.raises(ValueError, match="already"):
        table.add({"Email": "C@x", "Name": ""})


@pytest.mark.parametrize("key", ["missing@x", ""])
def test_a_missing_row_changes_nothing(tab, table, key):
    before = [list(row) for row in tab.values]
    with pytest.raises(KeyError):
        table.delete(key)
    assert tab.values == before


def test_missing_columns_are_explained():
    with pytest.raises(RuntimeError, match="setup_portal"):
        SheetTable(lambda: FakeTab(values=[["Email"]]), ["Email", "Name"], "Email").rows()


def test_a_failed_read_is_not_cached():
    answers = [RuntimeError("down"), "ok"]

    def load():
        answer = answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer

    cached = Cached(load)
    with pytest.raises(RuntimeError):
        cached.get()
    assert cached.get() == "ok"


def test_setup_adds_only_missing_tabs():
    class FakeSpreadsheet:
        tabs = [FakeTab("Members", [["Email"]])]

        def worksheets(self):
            return self.tabs

        def add_worksheet(self, title, rows, cols):
            self.tabs.append(FakeTab(title))
            return self.tabs[-1]

    spreadsheet = FakeSpreadsheet()
    assert set_up(spreadsheet) == ["GBMs", "Posts"]
    gbms = next(t for t in spreadsheet.tabs if t.title == "GBMs")
    assert len(gbms.values) == 9
    assert gbms.values[1][1:4] == ["2027-01-20", "20:00", "Intro"]
    assert set_up(spreadsheet) == []


def test_a_missing_setting_is_named(monkeypatch):
    class FakeClient:
        def open_by_key(self, key):
            raise AssertionError("should have stopped before this")

    monkeypatch.setenv("PORTAL_SHEET_ID", "")
    monkeypatch.setattr(GoogleData, "client", lambda self: FakeClient())
    with pytest.raises(RuntimeError, match="PORTAL_SHEET_ID"):
        GoogleData().members.rows()
