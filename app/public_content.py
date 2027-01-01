# app/public_content.py
# The words, people, photos and links on the public pages. Update this file each semester; no other code needs to change.
# The layout matches georgetowninvest.com as it was on January 1, 2027.

import os

# The Squarespace site still hosts the photos, the blog and the password-protected member pages.
# If georgetowninvest.com is ever pointed at this app, set OLD_SITE_URL to the site's squarespace.com address.
OLD_SITE = os.getenv("OLD_SITE_URL", "https://www.georgetowninvest.com").rstrip("/")
IMAGES = "https://images.squarespace-cdn.com/content/v1/5cd1dd7bb10f257a57f7cc14"

LOGO = f"{IMAGES}/1558370909111-CQFHPFA2NCIH317QVZRM/GCI-logo2.png"
PHOTOS = {
    "team": f"{IMAGES}/1737613958601-L1KKP4H2VFR76TE0VOO6/GCI_143.JPG",
    "meeting": f"{IMAGES}/1578801846198-0UGUUDN6ESHUHRUGHIR6/IMG_1802.JPG",
    "pitch": f"{IMAGES}/1b2438a4-db17-4494-8b53-59b31cd4b755/photo_2022-03-18_21-18-48.jpg",
    "structure": f"{IMAGES}/1630158746318-WSYSO8LBBTYQT91GUFUP/IMG_5478.JPG",
    "our_values": f"{IMAGES}/1578887525253-UZ7GZ16A0P49PH9K7C5W/IMG_7571.jpg",
    "training": f"{IMAGES}/1597776606073-TRHQRDWCZ85ZWIB04JUE/aab.jpg",
    "advanced": f"{IMAGES}/1597693353281-UCXOEROHVSWHCOXPXO9Y/image-asset.png",
    "investors": f"{IMAGES}/1560718591870-G3Y9ISA5O9VTGL1I6XDM/6097254883_a451006aaf_b.jpg",
    "tick": f"{IMAGES}/1597692187453-KVNBW36BRJCQDOTN1CD2/Tick-Blue.png",
    "arrow": f"{IMAGES}/1597694112663-YY05NMU2IF5TA6Q1T4AD/bullet-png-icon-7.png",
}
ANALYST_PHOTOS = [f"{IMAGES}/{path}" for path in (
    "1560715512283-74W9N1P7I379T366FNLO/IMG_7843.JPG", "1560714660954-TVGPCQSRI5L9TORBS5N8/IMG_7839.JPG",
    "1575003507211-DT1DVG4IOK0WOZB9I4DY/IMG_1924.jpg", "1560715577771-Y2MQ70TNI8SWU2NNQHJF/IMG_7852.JPG",
    "1560714774370-B3PMWCE8QP5ZM2X53SMF/IMG_7841.JPG", "1560715533363-MBTU5X3PWBXLEVYKXHLO/IMG_7846.JPG",
    "1575003131844-OJPXBWL5LDWX34PEV7RE/IMG_1911.jpg", "1560715621483-PJXWJ3UEWXNCN7WQBPQ2/IMG_7845.JPG",
    "1560715549814-3NWKCI3E2QUA36PON3FA/IMG_7842.JPG",
)]

TRAINING_FORM = "https://forms.gle/M8fbdaKmpWvNMPFN9"
ANALYST_FORM = "https://forms.gle/BUUcTJ1mps9GfSYB9"
INVESTOR_FORM = f"{OLD_SITE}/s/GCI_NewInvestorForm.docx"

# Put each semester's deadlines here.
TRAINING_BUTTON = "Sign up for training"
ANALYST_DATES = "Applications open at the start of each semester, and interviews follow soon after."

LINKEDIN = "https://www.linkedin.com/company/georgetown-collegiate-investors/"
INSTAGRAM = "https://www.instagram.com/georgetowninvest/"
PODCAST = "https://anchor.fm/the-gci-podcast"
BLOG = f"{OLD_SITE}/blog"
EMAIL = "contact@georgetowninvest.com"

# label, address, and the pages in its dropdown
MENU = [
    ("Home", "/", []),
    ("About", "/structure", [("Structure", "/structure"), ("Our Values", "/values"), ("Team", "/team")]),
    ("Team", "/team", []),
    ("Training", "/training-program", [
        ("Training Program", "/training-program"), ("Advanced Training", "/advanced-training"),
    ]),
    ("Apply", "/analysts", [("Analysts", "/analysts"), ("Investors", "/investors")]),
    ("Members", "/members", [
        ("Alumni Book", f"{OLD_SITE}/alumni-book"), ("Annual Report", f"{OLD_SITE}/annual-report"),
        ("Sector Research", f"{OLD_SITE}/sectorresearch"), ("Training Program", f"{OLD_SITE}/training-program-1"),
        ("Advanced Training", f"{OLD_SITE}/advanced-training-1"),
        ("General Body Meetings", f"{OLD_SITE}/general-body-meetings"),
        ("Pitches", f"{OLD_SITE}/pitches"), ("Panels", f"{OLD_SITE}/panels"),
    ]),
    ("Publications", "/blog", [("Blog", "/blog"), ("Podcast", PODCAST)]),
]

# name, logo, in the order of the live site's rows of eight
PLACEMENTS = [(name, f"{IMAGES}/{path}") for name, path in (
    ("Goldman Sachs", "1594322148850-514G8ZKIM3KOSRCPE2SQ/Goldman-Sachs-Logo-2020.jpg"),
    ("Morgan Stanley", "1614802032193-VEXFD31147UW0VFI3EFR/1200px-Morgan_Stanley_Logo_1.svg.jpg"),
    ("Blackstone", "1557263513292-7X0IQ96LCSAWKAKSPLW7/The_Blackstone_Group_logo_%282%29.svg.png"),
    ("J.P. Morgan", "1602116730853-VX3GX7NXDXV4PUYNAQHS/jpmor.png"),
    ("Lazard", "1557263513036-R6Y2Z9AFRWZXC8AKS278/lazard-logo-580x358.jpeg"),
    ("PJT Partners", "1598808352937-W0N07XQJMSKXOMUBM9DP/pjt.jpg"),
    ("KKR", "1598808286329-YL8APIPH0HO1WTMQAAOB/KKR_High_Res_Logo.jpg"),
    ("Centerview Partners", "1630367347707-S0ZGYE781LUX97TLB4UI/Screen+Shot+2021-08-30+at+7.48.33+PM.png"),
    ("Apollo", "1600790248431-IJNJHH99RA2C2TEUJNV1/apolloam.jpg"),
    ("Oaktree", "1598808637265-CEW1QOSGNFMFRT9ZJBGU/Oaktree-Logo.jpg"),
    ("Bank of America", "1722717724917-3H0X8H2U4UDQTG5YYGJS/bank-of-america-4-logo-png-transparent.png"),
    ("Jefferies", "1663445601052-NW77VUQ51UNUC5NAYGEH/Jefferies+Logo.jpg"),
    ("McKinsey & Company", "1598808618986-PN5ZGMA0T5WYYUP7DSAS/mckinsey-company-spotlight-2019-04-01-092748003.jpg"),
    ("UBS", "1557263513333-9C6J2C2P5CQAR8WSNU5E/ubs-logo-vector.png"),
    ("Evercore", "1663445627038-58YYGIQ8N6FFRCYD9CFT/Evercore+Logo.jpg"),
    ("Moelis", "1663445640983-VJUAXL0WI4L3VH6PG3F6/Moelis+Logo.jpg"),
    ("BNP Paribas", "1722717221142-YW76LJPU38GW2FWOOO1Y/BNP-Paribas-Logo-640x360.png"),
    ("Natixis", "1736394007091-M4NP6HPEH1L9787J73H2/NBP.F.png"),
    ("Deutsche Bank", "1722717321770-ZJU2YVAZ9Q55XBTVW8FC/Deutsche-Bank.jpg"),
    ("Baird", "1722717394941-M0FSGQ0F32FH52FA2XG6/images+%282%29.png"),
    ("BMO", "1722717398543-BPT2P8PWV6V034B3V5CX/images+%281%29.png"),
    ("RBC", "1722717402721-LGL30979JDEV4ZNYM571/images.png"),
    ("Mizuho", "1722717446749-TTW6QKM4L9V9T3T7FL4J/9irrJyDg_400x400.jpg"),
    ("Barclays", "1722717494229-GT3NY4BRJYEMNIJB2YTB/Barclays.jpg"),
)]
PARTNERS = [(name, f"{IMAGES}/{path}", url) for name, path, url in (
    ("Wall Street Oasis", "1631579161826-XX5PK74TYJFEJ3AIECOS/wsogallery.jpg", "https://www.wallstreetoasis.com/"),
    ("Smart Woman Securities", "1631579119365-LTD7753VGA08KG8W01GY/sws.jpg", "https://www.smartwomansecurities.com/"),
    ("Moneythink", "1598810596538-JAQD40UDLCPBMARD2VGF/mtgallery.jpg", "https://moneythink.org/"),
    ("Superday Reps", "1784683645303-LKVS4U7E4VV45GWPM0BO/%25E6%259C%25AA%25E5%2591%25BD%25E5%2590%258D%25E7%259A%2584"
                      "%25E8%25AE%25BE%25E8%25AE%25A1%2B%25282%2529.jpg", "https://superdayreps.com/"),
)]

WHAT_WE_DO = [
    ("Educate", "A full training program, mentors and help with careers, open to beginners."),
    ("Research", "Analysts study companies, follow the ones we already own and write reports, including GCI's Annual Report."),
    ("Invest", "Six sectors pitch the stocks they think we should buy or sell, and invested members vote on each pitch."),
]
# in the order people move through the club; the first three sit beside the photo
LADDER = [
    ("Trainee", "Goes to weekly sessions of GCI's own Training Program to learn the basics of finance, how to value "
                "a company, how markets work and how to present an idea."),
    ("Junior Analyst", "In a first semester as an analyst, helps with the research behind stock pitches "
                       "and reports, and can choose to have a mentor."),
    ("Analyst", "After a semester as a Junior Analyst, helps present pitches to the club and can "
                "lead an equity research report."),
    ("Senior Analyst", "Chosen by the Sector Head and Chief Investment Officer, about two or three in each sector. Runs the "
                       "weekly market update, teaches Advanced Training to Junior Analysts, and "
                       "leads on valuation and pitches. Also helps the Sector Head with the Annual Report."),
    ("Sector Head", "Manages the sector's part of the portfolio. Leads its research and pitches, shares out the work among "
                    "analysts, and writes the sector's pages of the Annual Report together with the Chief Investment "
                    "Officer."),
    ("The Board", "The chief officers (CEO, CIO, CTO, CFO, COO and CMO) and the vice presidents who work with "
                  "them. Together they run the club."),
]
# name, text, height of the icon, icon
VALUES = [(name, text, height, f"{IMAGES}/{path}") for name, text, height, path in (
    ("Diversity", "We want people from every background, with their own ideas. Each member's view is heard, and "
                  "it counts.", 80,
     "1596919381210-F234FLNEAG8IADYP4ZDE/Screen+Shot+2020-08-08+at+1.42.42+PM.png"),
    ("Meritocracy", "Members move up through dedication, talent and ambition, not the length of a resume.", 104,
     "1596919503495-MOSMU92CL4WE8KTCPJHW/Screen+Shot+2020-08-08+at+1.44.50+PM.png"),
    ("Impact", "Members leave with skills and support they can use long after they graduate.", 73,
     "1597120998843-SL0VWGR0X6MS8Z4FRF4H/Screen+Shot+2020-08-10+at+9.43.05+PM.png"),
    ("Integrity", "We're honest with each other and open about how we run.", 76,
     "1596919632365-F2QGSFKLEV5W3HAZKITH/Screen+Shot+2020-08-08+at+1.46.59+PM.png"),
    ("Teamwork", "We get there as a group, and we look out for one another along the way.", 77,
     "1596919695263-F3D9YL83QXABM4Q4EW72/Screen+Shot+2020-08-08+at+1.48.02+PM.png"),
    ("Performance", "We expect strong work and keep getting better at it.", 76,
     "1596919738005-P8MBAHMY5F6G09HTXNGT/Screen+Shot+2020-08-08+at+1.48.45+PM.png"),
)]

TRAINING_FACTS = ["Learn finance concepts", "Twice a week", "Hands-on Experience", "Midterm + Equity Report"]
TRAINING_TOPICS = [
    "Researching stocks", "Intro to investments & investment philosophies", "Basics of accounting & finance",
    "Basics of valuation (ratios & comps analysis)", "Discounted cash flow analysis",
    "Pitching a stock & crafting an equity report*",
]
ADVANCED_TOPICS = [
    "Stock screeners", "Using the Bloomberg Terminal", "Three statement model", "Comparable companies analysis (advanced)",
    "Discounted cash flow analysis (advanced)", "Sensitivity analysis in Excel", "10-K analysis (advanced)",
    "S-1 and proxy statements",
]
SAMPLE_REPORTS = [
    ("Nvidia", f"{OLD_SITE}/s/Sanjay-Gospodinov-Nvidia.pdf"),
    ("Lululemon", f"{OLD_SITE}/s/Allie-Hart-Lululemon.pdf"),
    ("Mastercard", f"{OLD_SITE}/s/Colette-Astier-Mastercard.pdf"),
]

# sector, percent of the portfolio, color: copied from the live site's chart, which adds up to 96.3%.
# This is typed in by hand, so update it when the portfolio changes. Public pages never read the sheets.
PORTFOLIO_BY_SECTOR = [
    ("TMT", 43.2, "#102c63"), ("PNR", 9.2, "#074be6"), ("C&R", 18.7, "#5192eb"), ("HC", 14.0, "#9eadd3"),
    ("IND", 11.2, "#e1dcfc"),
]

# The people below were copied from the live team page on January 1, 2027.
BOARD_OF_DIRECTORS = [
    {"name": name, "year": year, "role": role, "email": f"{inbox}@georgetowninvest.com",
     "linkedin": f"https://www.linkedin.com/in/{linkedin}/", "photo": f"{IMAGES}/{photo}", "bio": bio}
    for name, year, role, inbox, linkedin, photo, bio in (
        ("Samuel Cohen", "MSB ’28", "Chief Executive Officer", "ceo", "samuel-v-cohen",
         "e41f6a39-6d46-4e75-a491-b854318b5341/unnamed.webp",
         "Sam studies finance and accounting in the McDonough School of Business. He is also Chief Investment Officer of "
         "GADIF. In his free time he lifts weights and plays basketball at Yates."),
        ("Christian Spadini", "CAS ’26", "Chief Financial Officer", "cfo", "chrisspadini",
         "ef7fda04-6645-4b1b-8543-ed34e839dd6a/download-1.jpg",
         "Christian is a New Yorker studying economics and music in the College. He was GCI's Chief Marketing Officer and led "
         "the Power & Natural Resources sector. He is president of the Georgetown Italian Society, chairs the CAB Fair, and "
         "has interned at the Federal Reserve Board and the Treasury."),
        ("Aqib Khan", "SFS ’28", "Chief Financial Officer", "cfo", "aqib1khan",
         "7950cc42-e473-45d8-9e62-373e4dae0af3/Headshot.JPG",
         "Aqib studies international political economy in the SFS. He was VP of Finance and an analyst in Industrials and "
         "Healthcare. He belongs to AASA, and likes reading, working out and following football, baseball and basketball."),
        ("John Ehrmann", "CAS ’27", "Chief Operating Officer", "coo", "john-ehrmann-2797a9282",
         "11a7fb41-36f3-4908-baaa-846505779ca7/IMG_1654.jpeg",
         "John is from New York and studies economics and theology in the College. He was Vice President of Operations and an "
         "analyst in Industrials. He's a fan of auto racing and classic movies."),
        ("Kartikeya Dantuluri", "MSB ’28", "Chief Marketing Officer", "cmo", "kartikeya-dantuluri-22b335228",
         "1763750162379-7O0YM06DPV9DZG5UYGRG/IMG_0319.png",
         "Kartik is from Dallas and studies finance and accounting in the MSB, with a minor in entrepreneurship. He was VP of "
         "Marketing and a Healthcare analyst. He is part of Georgetown Global Consulting and Georgetown Impact "
         "Investing Group, "
         "and is an MSB Peer Ambassador. He enjoys basketball, new restaurants and being outdoors."),
        ("Artur Arakelyan", "MSB ’28", "Chief Training Officer", "cto", "artur-arakelyan-527a03271",
         "007a7c47-720c-4f1e-a6b5-aa0fec7258b0/IMG_3649.jpeg",
         "Artur was born in Armenia, grew up in Los Angeles, and studies finance and accounting in the MSB. He was VP of "
         "Training and a Healthcare analyst. He is treasurer of the Armenian Student Association, and likes chess, movies and "
         "time at Yates. He chose Lincoln International for a summer in M&A investment banking."),
        ("Angus Parker", "MSB ’28", "Chief Investment Officer", "cio", "angusparker2",
         "d63bdf3b-1ac4-40ce-bcb5-a3081548f40b/1764179592717.jpeg",
         "Angus is from San Francisco and studies finance and management in the McDonough School of Business. He led "
         "the Power & "
         "Natural Resources sector. He has studied strategic management at Oxford, where he advised a company on "
         "entering a new "
         "market, and has interned at an investment advisory firm, researching public and private companies for "
         "client portfolios."),
        ("Olivia Choi", "SFS ’28", "Director of Outreach", "outreach", "olivia-choi-851888327",
         "4cfd8c6c-035e-4edd-afd3-b06c6423ec18/IMG_6489.JPG",
         "Olivia studies international economics in the SFS, with minors in math and cognitive science. Born in Seoul, she "
         "moved to Pennsylvania at 11. She was an analyst in Consumer & Retail, and is on the boards of GUEDA and Vibe. She "
         "likes wakeboarding, skiing, baseball and Korean books."),
    )
]
VICE_PRESIDENTS = [(name, role, f"{IMAGES}/{path}") for name, role, path in (
    ("Nikesh Woerner", "Executive", "1773112735121-PY2G2MGFHHX7JZWZSZNY/image.png"),
    ("Yuchan Li", "HR", "1763749463041-69P8VF9VKRYE5P7AH5VE/F2025_Healy.jpg"),
    ("Veer Sidhu", "Marketing", "1773110138670-8V84R0CCB4E6H0ZDPN3W/IMG_0659.jpg"),
    ("Matthew Cipriani", "Finance", "1773109668921-Q3ORLCMCSOOQLLGR1WQS/mc3056%40georgetown.edu-000e96be.jpg"),
    ("Jennifer Hoover", "Operations", "1773113733902-QJJ3F30UWZTCHOUY1QCA/Jennifer+Hoover+Headshot.jpg"),
    ("Kevin Diep", "Investments", "1773112656455-7GVXVGXZE7O9BZS6G53Z/7B6A7846.JPG"),
    ("Nino Thongwandee", "Outreach", "1773112984477-TVKBCY9XM22P5V6DKL4F/1767105069413+%281%29.jpeg"),
    ("Zylina Sala", "Finance", "1773113662259-JMDSFZ9K18ONYE7LNYKB/0K0A3066.jpeg"),
)]
# sector, then the sector head and the junior sector head, each with a photo
SECTOR_LEADS = [
    (sector, [(head, "Sector Head", f"{IMAGES}/{head_photo}"), (junior, "Junior Sector Head", f"{IMAGES}/{junior_photo}")])
    for sector, head, head_photo, junior, junior_photo in (
        ("Technology, Media, & Telecom", "Adrian de Vernou", "60e429c1-0f52-4db0-8bbb-56c6a7f657fb/DSCF0035.jpg",
         "Landon Whayne", "473f0116-73f3-43c5-a786-78783d065139/Headshot+%281%29.jpg"),
        ("Industrials", "Nicholas Tanzi", "75ce3a3b-bdac-42db-98b5-f532e428c273/Screenshot+2026-02-21+190725.png",
         "Alex Chen", "4c35d2c9-8d14-4085-951d-ca768f22f2b1/Alex+Chen.jpg"),
        ("Economics & Risk", "Owen Dowicz", "3e2cc313-8dbc-47cc-ab78-acb71fb5a2ae/1749257197368.webp",
         "Merik Zhang", "24d1b42a-a275-4e76-b4a2-cea36120973e/unnamed+%281%29.png"),
        ("Consumer & Retail", "Austin Zhao", "3f0c03be-596a-482a-9b49-cdc6fcf7af2e/1725421757869.webp",
         "Ethan Choe", "c5a9484e-2ba9-4733-9df7-1ac41d717517/IMG_0539%2B%282%29.webp"),
        ("Healthcare", "Emma Robredo", "f60b3ac6-b51f-48c7-8de8-16cc684a248d/unnamed.png",
         "Veer Sidhu", "1773110138670-8V84R0CCB4E6H0ZDPN3W/IMG_0659.jpg"),
        ("Power & Natural Resources", "Sophia Zhao", "4c057a65-fbfb-4239-ba54-2e4fe4397d25/Headshot%2B%282%29.webp",
         "Nino Thongwandee", "8f3d0196-9657-43ad-b4ae-8b342bc3347a/1767105069413+%281%29.jpeg"),
    )
]

# title, author, date, link, photo: the newest first
POSTS = [(title, author, date, f"{BLOG}/{slug}", f"{IMAGES}/{photo}") for title, author, date, slug, photo in (
    ("Beyond the 400 Questions: Key Takeaways from GCI’s Recruiting Panel", "Artur Arakelyan", "April 19, 2026",
     "beyond-the-400-questions-key-takeaways-from-gcis-recruiting-panel-1",
     "1776632453417-6NYYFLZIFLERX70L6HDW/image1.png"),
    ("Do Not Bet on the Dollar’s Demise", "Thomas Gallagher", "March 10, 2026",
     "do-not-bet-on-the-dollars-demise",
     "1776116384679-YD5NTBW6AY9T7Y1VIZJ2/GettyImages-848755326-48dd2711646247648c4faebc98715119.jpg"),
    ("Alternative Investments III: The Pirate Stock Exchange", "Matthew Laborde", "February 7, 2022",
     "alternative-investments-iii-the-pirate-stock-exchange",
     "1644284804555-DK3WQLSSAQWNB0KR6NQB/unsplash-image-ZI33wmNexYI.jpg"),
    ("Alternative Investments Part II: Behind the Scenes of Cryptocurrency", "Christian Siaton", "January 26, 2022",
     "alternative-investments-part-ii-behind-the-scenes-of-cryptocurrency",
     "1643244865368-HI052IOHBFWMUGV1LCON/unsplash-image-JrjhtBJ-pGU.jpg"),
    ("Alternative Investments I: Fine Art and Its Digital Forms", "Erik Carstens", "January 19, 2022",
     "alternative-investments-i-fine-art-and-its-digital-forms",
     "1642643440070-21T92CZ1AT7BH9QHJKG3/unsplash-image-1rBg5YSi00c.jpg"),
    ("The New Reality of Monetary Policy", "Matthew Karwal", "December 1, 2021",
     "the-new-reality-of-monetary-policy",
     "1638409609676-A3R51RA4X5NJ4SS50FKQ/unsplash-image-Skfy8ljB7X4.jpg"),
    ("“What's your most unconventional advice?”", "Georgetown Collegiate Investors", "February 12, 2021",
     "unconventional-advice",
     "1613173566625-HSQ46J1W6GYFDYBWQ8FT/image.jpg"),
    ("GCI Market Research: 2020 Election and the Stock Market", "Georgetown Collegiate Investors", "November 3, 2020",
     "gci-market-research-2020-election-and-the-stock-market",
     "1604391869019-TI1VIHM2YF8B1W9V0D00/image.jpg"),
    ("A Primer on Hedging Oil", "Nick Gao", "November 1, 2020",
     "a-primer-on-hedging-oil",
     "1604212704548-MKCEQVAC1Q13O95CGGCN/image-asset.jpeg"),
    ("A critique of Robinhood's gamified interface", "Christine Ji", "August 7, 2020",
     "a-critique-of-robinhoods-gamified-interface",
     "1596825851276-SUBYN1O3P9YHUS02MLE2/iphone-4004683__480.jpg"),
    ("An Overview of Short Selling", "Kristina Yarovinsky", "July 22, 2020",
     "an-overview-of-short-selling",
     "1595461066742-L81E85BQHQVN62RFNNGW/image-asset.jpeg"),
    ("Is Stock Picking Just Glorified Gambling?", "Griffin McCombs", "July 11, 2020",
     "is-stock-picking-just-glorified-gambling",
     "1594480327652-D8SPDQDWAJV652Y6FEL6/image-asset.jpeg"),
    ("The Impact of International Relations on Foreign Investing & Investments", "Katie Wang", "June 30, 2020",
     "the-impact-of-international-relations-on-investing-amp-investments",
     "1593551692480-RPYDSPVU8N9WNQDM7P9Z/image-asset.jpeg"),
    ("Managing GCI's Risk", "Georgetown Collegiate Investors", "April 27, 2020",
     "managing-gcis-risk",
     "1587991243505-DTWJK3TDGDC9REZF3D3B/image-asset.jpeg"),
    ("Risk Management Terminology & Concepts", "Georgetown Collegiate Investors", "April 24, 2020",
     "risk-management-terminologyamp-concepts",
     "1587991368326-YXFWTPN44A5GTV48SB3Z/download.jpeg"),
)]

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
