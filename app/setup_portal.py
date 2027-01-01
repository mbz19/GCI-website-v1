# app/setup_portal.py
# Run once with: python -m app.setup_portal
# Adds the Members, GBMs and Posts tabs to the portal spreadsheet. Tabs that already exist are left alone.

import uuid

from app.sheets import PORTAL_TABS, GoogleData, setting

# the tentative Spring 2027 dates from the PRD, all Wednesdays at 8 pm
SPRING_2027 = [
    ("2027-01-20", "Intro"),
    ("2027-01-27", "Board pitch"),
    ("2027-02-10", "Sector pitch 1"),
    ("2027-02-24", "Sector pitch 2"),
    ("2027-03-10", "Sector pitch 3"),
    ("2027-03-24", "Sector pitch 4"),
    ("2027-04-07", "Sector pitch 5"),
    ("2027-04-21", "Sector pitch 6"),
]


def spring_2027_meetings():
    return [{"ID": uuid.uuid4().hex[:12], "Date": day, "Time": "20:00", "Topic": topic}
            for day, topic in SPRING_2027]


def set_up(spreadsheet):
    """Returns the names of the tabs it added."""
    existing = {tab.title for tab in spreadsheet.worksheets()}
    added = []
    for name, (columns, _) in PORTAL_TABS.items():
        if name in existing:
            continue
        rows = [columns]
        if name == "GBMs":
            rows += [[meeting.get(column, "") for column in columns] for meeting in spring_2027_meetings()]
        tab = spreadsheet.add_worksheet(title=name, rows=200, cols=len(columns))
        tab.update(rows, "A1", raw=True)
        added.append(name)
    return added


if __name__ == "__main__":
    tabs = set_up(GoogleData().client().open_by_key(setting("PORTAL_SHEET_ID")))
    print(f"Added: {', '.join(tabs)}" if tabs else "Nothing to do: every tab is already there.")
