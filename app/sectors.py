# app/sectors.py

# the sector tabs in GCI Positions (Live)
SECTORS = {
    "HC": "Healthcare",
    "E&R": "Economics and Risk",
    "IND": "Industrials",
    "TMT": "Technology, Media, and Telecom",
    "PNR": "Power & Natural Resources",
    "C&R": "Consumer & Retail",
    "FIG": "Financial Institutions Group",
}

ALIASES = {"P&NR": "PNR"}  # the public site writes it this way


def clean_sector(value):
    """Tidies a sector typed in a sheet, so " tmt" matches TMT. Unknown text is kept; blank -> None."""
    text = str(value or "").strip()
    code = text.upper().replace(" ", "")
    code = ALIASES.get(code, code)
    return code if code in SECTORS else (text or None)
