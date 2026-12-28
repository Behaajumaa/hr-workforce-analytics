"""Shared page layout for the Project 03 Power BI report (design option E, five pages).
Used by build_bg_pbi_p03.py (static backgrounds) and build_pbip_p03.py (visuals)."""
# tile tones: coral/peach only for exit and turnover numbers, teal/sage for everything else
GRID = {  # card boxes shared by every page
    "r2a": (96, 212, 548, 236), "r2b": (660, 212, 288, 236), "r2c": (964, 212, 292, 236),
    "r3a": (96, 464, 700, 232), "r3b": (812, 464, 444, 232),
}
TILE_W = (1160 - 3 * 16) / 4
TILE_X = [round(96 + i * (TILE_W + 16)) for i in range(4)]
ICON_Y = [104 + i * 52 for i in range(5)]   # sidebar icon centres: overview, people, flow, retention, pay

PAGES = [
    {"key": "people_overview", "tones": ["teal", "sage", "coral", "peach"], "name": "Overview", "title": "Workforce overview", "icon": 0, "year_pills": True,
     "tiles": None,   # overview tiles are fully dynamic (year switch)
     "cards": {"r2a": ("", "Employees at the end of each month · peak and today labelled"),   # title is a live measure
               "r2b": ("Why people left", "All exits since 2006"),
               "r2c": ("Top exit reasons", "Number of leavers"),
               "r3a": ("Departments", "Active employees · turnover = share of all hires who have left"),
               "r3b": ("Hiring sources", "Hires since 2006 · share who later left")}},
    {"key": "people", "tones": ["teal", "sage", "teal", "sage"], "name": "People", "title": "People", "icon": 1,
     "tiles": [("Active employees", "currently employed"), ("Women", "of active employees"),
               ("Average tenure", "years, active employees"), ("Average age", "years, active employees")],
     "cards": {"r2a": ("Gender by department", "Share of active employees"),
               "r2b": ("Age", "Active employees by age group"),
               "r2c": ("Tenure", "Active employees by years of service"),
               "r3a": ("Positions", "Active employees by job title"),
               "r3b": ("Race and ethnicity", "Active employees, as recorded")}},
    {"key": "talent_flow", "tones": ["teal", "coral", "sage", "teal"], "name": "Talent flow", "title": "Talent flow", "icon": 2,
     "tiles": [("Total hires", "since 2006"), ("Total exits", "since 2006"),
               ("Biggest hiring year", "most hires in one year"), ("Hires since 2016", "in the last three years")],
     "cards": {"r2a": ("Hires, exits and headcount", "Per calendar year · headcount at year end"),
               "r2b": ("Where hires come from", "All hires by channel type"),
               "r2c": ("Hires by department", "All hires since 2006"),
               "r3a": ("Hiring source quality", "All hires · turnover and share rated Exceeds"),
               "r3b": ("How long leavers stayed", "Leavers by years of service at exit")}},
    {"key": "retention", "tones": ["coral", "peach", "coral", "sage"], "name": "Retention", "title": "Retention", "icon": 3,
     "tiles": [("Turnover", "of everyone hired has left"), ("Left by choice", "voluntary exits"),
               ("Let go", "terminated for cause"), ("Median stay of leavers", "years before leaving")],
     "cards": {"r2a": ("Turnover by department", "Share of each department's hires who have left"),
               "r2b": ("Exit reasons", "Leavers by reason family"),
               "r2c": ("Turnover by engagement", "Share who left, by engagement score"),
               "r3a": ("Managers", "Team size since 2006 and share who have left"),
               "r3b": ("Turnover by hiring year", "Share of each year's hires who have left")}},
    {"key": "pay_performance", "tones": ["teal", "sage", "teal", "sage"], "name": "Pay & performance", "title": "Pay &amp; performance", "icon": 4,
     "tiles": [("Median salary", "active employees"), ("Women's median pay", "as a share of men's"),
               ("Meet or exceed", "of active employees"), ("Engagement", "average score out of 5")],
     "cards": {"r2a": ("Median salary by department", "Active employees, women and men · Executive Office (1 person) not shown"),
               "r2b": ("Performance ratings", "Active employees by latest score"),
               "r2c": ("Salary bands", "Active employees by annual salary"),
               "r3a": ("Performance and wellbeing", "All employees by latest performance score"),
               "r3b": ("Lateness", "Late at least once in the last 30 days vs on time")}},
]
