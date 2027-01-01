# app/public_content.py
# The words, people and links on the public pages. Update this file each semester; no other code needs to change.

import os

# The Squarespace site still hosts the photos, the blog and the password-protected member pages.
# If georgetowninvest.com is ever pointed at this app, set OLD_SITE_URL to the site's squarespace.com address.
OLD_SITE = os.getenv("OLD_SITE_URL", "https://www.georgetowninvest.com").rstrip("/")
IMAGES = "https://images.squarespace-cdn.com/content/v1/5cd1dd7bb10f257a57f7cc14"

PHOTOS = {
    "team": f"{IMAGES}/1737613958601-L1KKP4H2VFR76TE0VOO6/GCI_143.JPG",
    "about": f"{IMAGES}/1578801846198-0UGUUDN6ESHUHRUGHIR6/IMG_1802.JPG",
}

TRAINING_FORM = "https://forms.gle/M8fbdaKmpWvNMPFN9"
ANALYST_FORM = "https://forms.gle/BUUcTJ1mps9GfSYB9"
INVESTOR_FORM = f"{OLD_SITE}/s/GCI_NewInvestorForm.docx"

LINKEDIN = "https://www.linkedin.com/company/georgetown-collegiate-investors/"
INSTAGRAM = "https://www.instagram.com/georgetowninvest/"
PODCAST = "https://anchor.fm/the-gci-podcast"
BLOG = f"{OLD_SITE}/blog"

FACTS = [("1994", "founded"), ("250+", "invested partners"), ("80+", "analysts"), ("$150k+", "under management")]

PLACEMENTS = [
    "Goldman Sachs", "Morgan Stanley", "J.P. Morgan", "Bank of America", "Blackstone", "KKR", "Apollo",
    "Oaktree", "Lazard", "PJT Partners", "Jefferies", "Evercore", "Moelis", "Barclays", "Deutsche Bank", "UBS",
    "BNP Paribas", "McKinsey",
]
PARTNERS = [
    ("Wall Street Oasis", "https://www.wallstreetoasis.com/"),
    ("Smart Woman Securities", "https://www.smartwomansecurities.com/"),
    ("Moneythink", "https://moneythink.org/"),
    ("Superday Reps", "https://superdayreps.com/"),
]

VALUES = [
    ("Diversity", "People, ideas and investments from every background, with room for each member's view."),
    ("Meritocracy", "Dedication, talent and ambition count for more than a resume."),
    ("Impact", "Members leave with skills they can use."),
    ("Integrity", "Honest members and an open structure."),
    ("Teamwork", "We get there as a group."),
    ("Performance", "We expect strong work and keep improving it."),
]

# in the order people move through the club
LADDER = [
    ("Trainee", "Learns finance, valuation, markets and presenting in the training program."),
    ("Junior analyst", "In a first semester, researches for pitches and reports, with an optional mentor."),
    ("Analyst", "Presents pitches and can lead an equity research report."),
    ("Senior analyst", "Runs market updates and advanced training, and leads on valuation. Two or three per sector."),
    ("Sector head", "Manages the sector's investments and leads its research and pitches."),
    ("Board", "Runs the club: the chief officers and their vice presidents."),
]

TRAINING_TOPICS = [
    "Researching stocks", "Investment basics and philosophies", "Accounting and finance", "Ratios and comparable companies",
    "Discounted cash flow", "Pitching a stock and writing an equity report",
]
ADVANCED_TOPICS = [
    "Stock screeners", "The Bloomberg Terminal", "Three-statement models", "Advanced comparable companies",
    "Advanced discounted cash flow", "Sensitivity analysis in Excel", "Reading a 10-K", "S-1 and proxy statements",
]
SAMPLE_REPORTS = [
    ("Nvidia", f"{OLD_SITE}/s/Sanjay-Gospodinov-Nvidia.pdf"),
    ("Lululemon", f"{OLD_SITE}/s/Allie-Hart-Lululemon.pdf"),
    ("Mastercard", f"{OLD_SITE}/s/Colette-Astier-Mastercard.pdf"),
]

# name, class, role, email: copied from the live team page on January 1, 2027
BOARD_OF_DIRECTORS = [
    ("Samuel Cohen", "MSB ’28", "Chief Executive Officer", "ceo@georgetowninvest.com"),
    ("Christian Spadini", "CAS ’26", "Chief Financial Officer", "cfo@georgetowninvest.com"),
    ("Aqib Khan", "SFS ’28", "Chief Financial Officer", "cfo@georgetowninvest.com"),
    ("John Ehrmann", "CAS ’27", "Chief Operating Officer", "coo@georgetowninvest.com"),
    ("Kartikeya Dantuluri", "MSB ’28", "Chief Marketing Officer", "cmo@georgetowninvest.com"),
    ("Artur Arakelyan", "MSB ’28", "Chief Training Officer", "cto@georgetowninvest.com"),
    ("Angus Parker", "MSB ’28", "Chief Investment Officer", "cio@georgetowninvest.com"),
    ("Olivia Choi", "SFS ’28", "Director of Outreach", "outreach@georgetowninvest.com"),
]
VICE_PRESIDENTS = [
    ("Nikesh Woerner", "Executive"), ("Yuchan Li", "HR"), ("Veer Sidhu", "Marketing"), ("Matthew Cipriani", "Finance"),
    ("Jennifer Hoover", "Operations"), ("Kevin Diep", "Investments"), ("Nino Thongwandee", "Outreach"),
    ("Zylina Sala", "Finance"),
]
# sector, sector head, junior sector head
SECTOR_LEADS = [
    ("Technology, Media & Telecom", "Adrian de Vernou", "Landon Whayne"),
    ("Industrials", "Nicholas Tanzi", "Alex Chen"),
    ("Economics & Risk", "Owen Dowicz", "Merik Zhang"),
    ("Consumer & Retail", "Austin Zhao", "Ethan Choe"),
    ("Healthcare", "Emma Robredo", "Veer Sidhu"),
    ("Power & Natural Resources", "Sophia Zhao", "Nino Thongwandee"),
]

# title, author, month, link: the newest first
POSTS = [
    ("Beyond the 400 Questions: Key Takeaways from GCI’s Recruiting Panel", "Artur Arakelyan", "April 2026",
     f"{BLOG}/beyond-the-400-questions-key-takeaways-from-gcis-recruiting-panel-1"),
    ("Do Not Bet on the Dollar’s Demise", "Thomas Gallagher", "March 2026", f"{BLOG}/do-not-bet-on-the-dollars-demise"),
    ("Alternative Investments III: The Pirate Stock Exchange", "Matthew Laborde", "February 2022",
     f"{BLOG}/alternative-investments-iii-the-pirate-stock-exchange"),
    ("Alternative Investments II: Behind the Scenes of Cryptocurrency", "Christian Siaton", "January 2022",
     f"{BLOG}/alternative-investments-part-ii-behind-the-scenes-of-cryptocurrency"),
    ("Alternative Investments I: Fine Art and Its Digital Forms", "Erik Carstens", "January 2022",
     f"{BLOG}/alternative-investments-i-fine-art-and-its-digital-forms"),
    ("The New Reality of Monetary Policy", "Matthew Karwal", "December 2021", f"{BLOG}/the-new-reality-of-monetary-policy"),
]

# shown inside the member portal; the old site asks for its own password on some of these
MEMBER_LINKS = [
    ("Alumni Book", f"{OLD_SITE}/alumni-book"),
    ("Sector Research", f"{OLD_SITE}/sectorresearch"),
    ("Annual Report", f"{OLD_SITE}/annual-report"),
    ("Training materials", f"{OLD_SITE}/training-program-1"),
    ("Advanced training materials", f"{OLD_SITE}/advanced-training-1"),
    ("Past GBMs", f"{OLD_SITE}/general-body-meetings"),
    ("Pitches", f"{OLD_SITE}/pitches"),
    ("Panels", f"{OLD_SITE}/panels"),
]
