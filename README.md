# GCI website and member portal

The website for **Georgetown Collegiate Investors (GCI)**, with a login in the top right corner that opens a private portal. One Flask app, three parts:

| Part | Address | Who can open it |
|---|---|---|
| **Public site** | `/`, `/structure`, `/values`, `/team`, `/training-program`, `/advanced-training`, `/analysts`, `/investors`, `/blog` | Everyone |
| **Member portal** | `/members/...` | People on the member list, signed in with Google |
| **Board admin** | `/admin/...` | Board members |

Data lives in Google Sheets. There is no database.

## Who can do what

| | Member | Sector head | Board |
|---|---|---|---|
| Attendance | Own record | Own record | Everyone's |
| Market updates | Read | Read, write, edit their own | Read, edit or remove any |
| Announcements | Read | Read | Read, write, pin, edit, remove |
| GBM dates | View | View | Add, change, cancel |
| Portfolio | View all holdings | View all holdings | Also sell alerts, sell suggestions, add a holding |
| Member list | No | No | Add, edit, remove |
| Board members | No | No | Add, edit, remove |
| Holdings sheet | No | No | Switch to another Google Sheet |

The rules for posts are in `app/posts.py`. Every other board-only page has `@board_required`. Every page outside `public_routes.py` needs a sign-in, including pages added later, and a test checks this.

## Try it with made-up data

No Google account, sheets or `.env` needed:

```bash
pip install -r requirements.txt
```

```bash
python demo.py
```

Open http://127.0.0.1:5050, click **Login** and pick a role. Nothing is saved.

## Project structure

```
├── app/                      # plain Python logic (no Flask)
│   ├── public_content.py     # the words, people and links on the public site: edit this each semester
│   ├── members.py            # member list and roles
│   ├── meetings.py           # GBM dates
│   ├── attendance.py         # check-in rules and attendance rates
│   ├── posts.py              # announcements and market updates, and who can change them
│   ├── portfolio.py          # gain/loss, return, weights, sorting
│   ├── suggestions.py        # sell alerts and sell suggestions
│   ├── new_holding.py        # the add-a-holding form and its sheet row
│   ├── settings.py           # board members and the choice of holdings sheet
│   ├── sheets.py             # the only file that calls Google Sheets
│   ├── tables.py             # reads and changes rows, with a one-minute cache
│   └── setup_portal.py       # creates the portal sheet's tabs
├── web_app/
│   ├── __init__.py           # create_app()
│   ├── auth.py               # Google sign-in and the check before every page
│   ├── routes/               # one file per area; public_routes.py is the public site
│   ├── static/               # site.css for every page (type, header, footer), then portal.css or public.css
│   └── templates/            # public/ has the public pages
├── demo.py                   # the made-up data version
└── test/
```

## Setup

Use the club's Google account for all of this, not one person's.

### 1. Service account

The sheets stay private, and the app reads them with its own Google account.

1. In the [Google Cloud Console](https://console.cloud.google.com/), create a project and enable the **Google Sheets API**.
2. Go to **IAM & Admin → Service Accounts** and create one. Skip the optional steps.
3. Under its **Keys**, choose **Add key → Create new key → JSON**. Save the file as `google-credentials.json` in the project root. **Never commit it.**

### 2. Sheets

1. Create a new, empty Google Sheet for the portal. It will hold the member list, GBM dates and posts.
2. Share the sheets with the service account's email (it ends in `.iam.gserviceaccount.com`): the **portal** and **holdings** sheets as **Editor**, and the **attendance responses** sheet as **Viewer**.
3. Once the app works, set **General access** to **Restricted** on the holdings and attendance sheets. They no longer need to be open to anyone with the link.
4. In the holdings sheet, check that row 9 has the headers `Sell below`, `Sell above` and `Sector` in columns M, N and O, and fill in a sector for each holding.

### 3. Google sign-in

1. In the same Cloud project, set up the **OAuth consent screen** for external users. Publish it, since a project in testing only lets in people you list.
2. Go to **Credentials → Create credentials → OAuth client ID → Web application**.
3. Add these **Authorized redirect URIs**, using your real address in the second: `http://127.0.0.1:5000/login/callback` and `https://your-address/login/callback`.

### 4. `.env` file in the project root

```
SECRET_KEY=a-long-random-string
GOOGLE_CLIENT_ID=from-step-3
GOOGLE_CLIENT_SECRET=from-step-3
GOOGLE_CREDENTIALS_FILE=google-credentials.json
PORTAL_SHEET_ID=from-the-sheet-url
HOLDINGS_SHEET_ID=from-the-sheet-url
HOLDINGS_GID=from-the-sheet-url
ATTENDANCE_SHEET_ID=from-the-sheet-url
ATTENDANCE_GID=from-the-sheet-url
BOARD_EMAILS=netid@georgetown.edu
CHECK_IN_FORM_URL=https://forms.gle/your-form
```

The IDs are in each sheet's address: `https://docs.google.com/spreadsheets/d/`**`SHEET_ID`**`/edit#gid=`**`GID`**

- `SECRET_KEY` signs the login cookie. Anyone who knows it can sign in as anyone. Make one with `python -c "import secrets; print(secrets.token_hex(32))"`.
- `BOARD_EMAILS` (comma-separated) always have board access, and can't be removed in the portal. Use it for the first board member, then add the rest under **Admin → Board members**.
- `HOLDINGS_SHEET_ID` and `HOLDINGS_GID` are the starting holdings sheet. The board can switch to another one under **Admin → Holdings sheet**.
- Optional: `CONTACT_EMAIL` (shown to people who aren't on the list, `coo@georgetowninvest.com` by default), `ALLOWED_EMAIL_DOMAINS` (`georgetown.edu` by default) and `OLD_SITE_URL` (see "Moving the domain").

`ADMIN_KEY` and `GOOGLE_SHEETS_API_KEY` from the earlier version are no longer used. Delete the old API key in the Cloud Console.

### 5. Create the tabs and check the connection

```bash
python -m app.setup_portal
```

This adds the Members, GBMs, Posts, Board and Settings tabs, with the eight tentative Spring 2027 dates. It's safe to run again.

```bash
python -m app.sheets
```

### 6. Run it

```bash
flask --app web_app run --debug
```

Open http://127.0.0.1:5000. Without `--debug`, the login cookie only works over https.

Add members on the Admin page, or paste many at once into the Members tab: `Email`, `Name`, `Role` (Member, Sector head or Board), `Sector` (HC, E&R, IND, TMT, PNR, C&R or FIG) and `Joined`.

## Putting it online

Start command:

```bash
gunicorn --workers 1 --threads 8 "web_app:create_app()"
```

Keep **one worker**, so every page shares the same cache and two changes can't collide. Set the `.env` values in the host's settings, and upload `google-credentials.json` as a secret file.

On Render's free plan, the first visit after 15 idle minutes takes about a minute. That now affects the public site as well as the portal, so an always-on plan (about $7 a month) is worth it before launch.

### Moving the domain

The public pages copy the layout and page addresses of the Squarespace site as of January 2027. Its fonts need an Adobe Fonts license, so these pages use the closest free ones; the note at the top of `site.css` says how to switch.

The blog posts, photos, sample PDFs, investor form and the password-protected member pages are still on Squarespace, and this site links to them. **Keep Squarespace running.** Before pointing `georgetowninvest.com` here, set `OLD_SITE_URL` to the site's `squarespace.com` address, or those links will lead back to this app.

## How attendance counts

A check-in counts when all of these are true:
- It comes from someone on the member list. Turn on **Collect email addresses → Verified** in the form, which adds an `Email Address` column. A typed NetID is only used for older rows without an email.
- It was on the date of a GBM that isn't cancelled, between its start time and one hour later.
- It has the right code, if the board set one for that meeting. This needs a form question with the word "code" in its title. Leave the code blank to skip this check.

A meeting counts toward rates once it ends. Meetings before someone's `Joined` date don't count for them. Form timestamps use the sheet's time zone, so set it to Eastern under **File → Settings**.

Only dates on the GBM list count. To include Fall 2026, add those dates on the GBMs page.

## Holdings

- Read from row 10 down, columns B to O: Company Name, Symbol, Qty, Cost/share, Cost, Price, Mkt value, Total % Change, Weekly % Change, Gain, P/E, Sell below, Sell above, Sector.
- Type sell limits as plain numbers: `20`, not `20%`. Blank means no alert.
- **Add a holding** inserts a row in A–Z order with the same formulas as the others. To change or remove one, edit the sheet.

Edits made directly in any sheet show up within a minute.

To switch sheets, share the new one with the service account as an **Editor**, then paste the address of its holdings tab into **Admin → Holdings sheet**. The app shows what it finds before anything changes. The new sheet needs the same layout.

## Board members

**Admin → Board members** shows everyone who can open Admin. Someone can be there because they were added on that page, have the Board role on the member list, or are in `BOARD_EMAILS`. Removing them keeps them on the member list as a regular member. Someone added only on that page has no attendance record, so add them to the member list too if theirs should count.

## Testing

```bash
python -m pytest
```

The tests use made-up data and never call Google. GitHub Actions runs them on every push and pull request to `main`.

## Known limitations

- A holding added here isn't copied into that sector's own tab (HC, TMT, ...).
- Prices come from `GOOGLEFINANCE` and can be 20 minutes late.
- Not in this version: check-in inside the portal, notifications, pitches, voting, event sign-ups and alumni access.

## Authors

Julian and Merik
