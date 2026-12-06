"""Story data for the Saturday 5 December 2026 world front page.

Every drawn story happened, or was first reported, on Saturday 5 December
2026 (UTC). Where a story began earlier the card names only the 5 Dec
development. Sources are the outlets that carried it that day.
"""

DAY = "SATURDAY 5 DECEMBER 2026"

TOP_LINE = ("Fort Hood gunman executed by firing squad  ·  Russian barrage on Kyiv, Kaniv dam  ·  "
            "Pakistan mine siege ends, 8 dead  ·  Fujian tunnel fire kills 26  ·  Gambia votes")

# status: CONFIRMED (2+ outlets) / REPORTED (one outlet) / OFFICIAL (statement or data) / CLAIM (one side)
LARGE = [
    dict(n=1, place="FORT HOOD, TEXAS · US · JUSTICE", scene="forthood", tag="1st SINCE 1961",
         head=["Army executes", "Fort Hood gunman"],
         body=["Nidal Hasan, who killed 13 there in 2009, shot",
               "by firing squad; top court refused last appeal."],
         why="First US military execution in 65 years.",
         src="Sat 5 Dec · AP · BBC · Al Jazeera", status="CONFIRMED",
         pin=(31.13, -97.78)),
    dict(n=2, place="KYIV & KANIV, UKRAINE · WAR", scene="ukraine", tag="8+ DEAD",
         head=["Russia pounds Kyiv,", "targets Kaniv dam"],
         body=["25 cruise missiles, 123 drones, Kyiv says.",
               "At least 8 killed across Ukraine, officials say."],
         why="Dam is a Dnipro crossing; EU: could be war crimes.",
         src="Sat 5 Dec · AP · Reuters · Euronews", status="CONFIRMED",
         pin=(50.45, 30.52)),
    dict(n=3, place="REKO DIQ, PAKISTAN · SECURITY", scene="rekodiq", tag="8 DEAD",
         head=["Mine siege ends:", "8 dead, 3 foreign"],
         body=["Army ends hostage siege at Barrick copper-gold",
               "camp; all 7 gunmen killed, officials say."],
         why="Huge copper-gold project; operations suspended.",
         src="Sat 5 Dec · Reuters · BBC · Dawn", status="CONFIRMED",
         pin=(29.12, 62.07)),
]

SMALL = [
    dict(n=4, place="FUJIAN, CHINA · DISASTER", scene="tunnel", tag="26 DEAD",
         head=["Tunnel truck fire", "kills 26"],
         body=["Fire began late Fri; toll given Sat"],
         src="Sat 5 Dec · AP · Reuters", status="CONFIRMED", pin=(26.67, 119.55)),
    dict(n=5, place="STRAIT OF HORMUZ · OIL", scene="tankers", tag="UNVERIFIED",
         head=["Iran: 5 tankers", "blew up in strait"],
         body=["IRGC claim; AP could not verify it"],
         src="Sat 5 Dec · IRGC via AP", status="CLAIM", pin=(26.57, 56.25)),
    dict(n=6, place="SAUDI-LED COALITION", scene="saudi", tag="PORT HIT",
         head=["Saudis vow to hit", "back at Houthis"],
         body=["After Houthi hit on Farasan port"],
         src="Sat 5 Dec · Reuters · coalition", status="OFFICIAL", pin=(24.71, 46.68)),
    dict(n=7, place="DOHA, QATAR · DIPLOMACY", scene="doha", tag="IRAN-SAUDI TALKS",
         head=["Iran FM: deal with", "US 'within reach'"],
         body=["Araghchi meets Saudi FM"],
         src="Sat 5 Dec · AP · Times of Israel", status="CONFIRMED", pin=(25.29, 51.53)),
    dict(n=8, place="THE GAMBIA · ELECTION", scene="gambia", tag="1.15M VOTERS",
         head=["Gambians vote by", "dropping marbles"],
         body=["Barrow seeks a third term"],
         src="Sat 5 Dec · AP · Reuters", status="CONFIRMED", pin=(13.45, -16.58)),
    dict(n=9, place="ISRAEL · POLITICS", scene="knesset", tag="27 = 27",
         head=["Bennett's party", "joins Eisenkot"],
         body=["Yashar ties Likud on 27 seats"],
         src="Sat 5 Dec · Times of Israel", status="REPORTED", pin=(31.78, 35.22)),
    dict(n=10, place="ABU DHABI · FORMULA 1", scene="f1", tag="POLE",
         head=["Hadjar takes his", "first F1 pole"],
         body=["Pole for the season's final race"],
         src="Sat 5 Dec · Road & Track", status="REPORTED", pin=(24.47, 54.60)),
    dict(n=11, place="FRENCH GUIANA · HISTORY", scene="burial", tag="1892 → 2026",
         head=["'Human zoo' dead", "buried at home"],
         body=["Six shown in Paris in 1892"],
         src="Sat 5 Dec · AP", status="REPORTED", pin=(5.48, -53.21)),
    dict(n=12, place="NAURU · FIJI · HEALTH", scene="nauru", tag="HIV TEST",
         head=["HIV tests ordered", "for Fiji arrivals"],
         body=["Fiji declared an HIV emergency"],
         src="Sat 5 Dec · AFP", status="REPORTED", pin=(-0.53, 166.92)),
    dict(n=13, place="VENEZUELA · POLITICS", scene="convoy", tag="NO INJURIES",
         head=["Objects thrown at", "Machado convoy"],
         body=["No injuries, a witness says"],
         src="Sat 5 Dec · Reuters", status="REPORTED", pin=(8.59, -71.14)),
]

ALSO = [
    ("Luhansk", "Russia says Ukraine strike kills 3", "CLAIM"),
    ("Russia", "says it downed 92 Ukrainian drones", "CLAIM"),
    ("UK", "MI6 says 600,000+ Russian troops killed", "OFFICIAL"),
    ("UAE", "tanker hit off Fujairah, no one hurt", "OFFICIAL"),
    ("Iran", "IRGC says it seized a US sea drone", "CLAIM"),
    ("Yemen", "Houthis threaten Aramco HQ", "CLAIM"),
    ("Lebanon", "Hezbollah protests in 5th day", "CONFIRMED"),
    ("Syria", "al-Sharaa seeks Israel security deal", "REPORTED"),
    ("Gaza", "envoy: force to help disarm Hamas", "REPORTED"),
    ("US", "Mike Waltz named press secretary", "OFFICIAL"),
    ("Belgium", "PM calls crisis coalition talks", "REPORTED"),
    ("Lebanon", "Belgian king visits UN force", "REPORTED"),
    ("Uganda", "bus-taxi crash kills 10", "REPORTED"),
    ("Afghanistan", "Kunar landslide kills 3", "REPORTED"),
    ("Croatia", "dachshunds parade in Zagreb", "REPORTED"),
]

NUMBERS = [
    ("65", "years since last US", "military execution", 1),
    ("148", "cruise missiles +", "drones, Kyiv says", 2),
    ("8", "killed in Reko Diq", "siege, 3 foreign", 3),
    ("26", "dead in Fujian", "tunnel fire", 4),
    ("5", "tankers Iran says", "blew up (unverified)", 5),
]

DATE_CHECK = ("DATE CHECK, not 5 Dec news:  US F-16 lost off Oman: Fri 4 Dec  ·  Bolton gets 6 months: Fri 4 Dec  ·  "
              "Bitcoin below $50k: 4 Dec  ·  Reko Diq attack began: Fri 4 Dec")

CONTINENTS = 6
