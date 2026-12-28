"""Project 03 - Power BI page backgrounds for design option E (HR platform), one per page.
Only static chrome is drawn (sidebar with the current page highlighted, tiles, card shapes, fixed titles);
every number, dynamic label and chart is a Power BI visual placed on top.
Usage: python build_bg_pbi_p03.py <out_dir>   ->  bg_<page key>.svg"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from p03_pages import PAGES, GRID, TILE_W, TILE_X, ICON_Y

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
BG, SURF, LINE = "#F4F6F6", "#FFFFFF", "#E3E9E9"
INK, BODY, MUTED = "#192B32", "#4A5A60", "#87979B"
GREEN, GREEN_LT = "#194350", "#E5EEEE"   # Color Hunt 194350 / 9DBEB8 / FF8882 / FFC2B4
TILES = [("#E5EEEE", "#194350"), ("#EAF3F1", "#5E8F88"), ("#FFEBE8", "#D45F59"), ("#FFF3EE", "#B9694F")]   # (tile tint, text-safe accent)
TONE = {"teal": TILES[0], "sage": TILES[1], "coral": TILES[2], "peach": TILES[3]}
F = "Plus Jakarta Sans"


def build(pg):
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">', f'<rect width="1280" height="720" fill="{BG}"/>']
    A = o.append
    def t(x, y, s, size, fill, w=400, anchor="start"):
        A(f'<text x="{x}" y="{y}" font-family="{F}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}">{s}</text>')
    def r(x, y, w, h, fill, rx=0, extra=""):
        A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" {extra}/>')

    # sidebar: five page icons, current page highlighted
    r(0, 0, 72, 720, SURF); A(f'<line x1="72.5" y1="0" x2="72.5" y2="720" stroke="{LINE}"/>')
    r(20, 20, 32, 32, GREEN, 9); t(36, 41, "P", 15, "#FFFFFF", 600, "middle")
    for i, ic in enumerate(["grid", "people", "flow", "chart", "pay"]):
        cy = ICON_Y[i]; on = i == pg["icon"]; c = GREEN if on else MUTED
        if on: r(16, cy - 20, 40, 40, GREEN_LT, 10)
        if ic == "grid":
            for dx, dy in [(-6, -6), (2, -6), (-6, 2), (2, 2)]: r(36 + dx, cy + dy, 6, 6, "none", 1.5, f'stroke="{c}" stroke-width="1.5"')
        elif ic == "people":
            A(f'<circle cx="36" cy="{cy-4}" r="4" fill="none" stroke="{c}" stroke-width="1.5"/><path d="M28 {cy+8} q8 -10 16 0" fill="none" stroke="{c}" stroke-width="1.5"/>')
        elif ic == "flow":
            A(f'<path d="M28 {cy-4} h14 l-3 -3 M44 {cy+4} h-14 l3 3" fill="none" stroke="{c}" stroke-width="1.5" stroke-linecap="round"/>')
        elif ic == "chart":
            A(f'<path d="M29 {cy+7} v-6 M35 {cy+7} v-12 M41 {cy+7} v-9" stroke="{c}" stroke-width="2" stroke-linecap="round"/>')
        else:
            A(f'<rect x="27" y="{cy-6}" width="18" height="12" rx="2" fill="none" stroke="{c}" stroke-width="1.5"/><circle cx="36" cy="{cy}" r="2.5" fill="none" stroke="{c}" stroke-width="1.5"/>')
    # header
    t(96, 46, pg["title"], 24, INK, 600)
    dx = 676 if pg.get("year_pills") else 1028
    r(dx, 28, 228, 36, SURF, 10, f'stroke="{LINE}"'); t(dx + 14, 50, "Department", 11, MUTED, 500)
    A(f'<line x1="{dx+88.5}" y1="36" x2="{dx+88.5}" y2="56" stroke="{LINE}"/>')
    if pg.get("year_pills"): r(920, 28, 336, 36, "#EAEFEF", 10)
    # KPI tiles
    for i, (bg, ac) in enumerate(TONE[t_] for t_ in pg["tones"]):
        x = TILE_X[i]
        r(x, 92, TILE_W, 104, bg, 16)
        A(f'<circle cx="{x+TILE_W-32}" cy="124" r="14" fill="{SURF}"/><circle cx="{x+TILE_W-32}" cy="124" r="4" fill="{ac}"/>')
        if pg["tiles"]:
            lab, sub = pg["tiles"][i]
            t(x + 20, 122, lab, 12, BODY, 500); t(x + 20, 184, sub, 11, ac, 600)
    # cards
    for k, (title, sub) in pg["cards"].items():
        x, y, w, h = GRID[k]
        r(x, y, w, h, SURF, 16, f'stroke="{LINE}"'); t(x + 20, y + 32, title, 14, INK, 600); t(x + 20, y + 50, sub, 11, MUTED)
    if pg["key"] == "people":   # legend for the gender chart (keeps the chart tall enough for six departments)
        x, y, w, h = GRID["r2a"]
        A(f'<circle cx="{x+w-112}" cy="{y+28}" r="4" fill="{GREEN}"/>'); t(x + w - 104, y + 32, "Women", 11, BODY)
        A(f'<circle cx="{x+w-56}" cy="{y+28}" r="4" fill="#9DBEB8"/>'); t(x + w - 48, y + 32, "Men", 11, BODY)
    if pg["key"] == "people_overview":   # headcount chapters legend
        x, y, w, h = GRID["r2a"]
        A(f'<rect x="{x+w-170}" y="{y+23}" width="14" height="4" rx="2" fill="{GREEN}"/>'); t(x + w - 150, y + 29, "Growing", 11, BODY)
        A(f'<rect x="{x+w-88}" y="{y+23}" width="14" height="4" rx="2" fill="#E8706A"/>'); t(x + w - 68, y + 29, "Shrinking", 11, BODY)
    if pg["key"] == "people_overview":   # donut legend
        r(820, 312, 8, 8, "#E8706A", 2); t(834, 320, "Chose to leave", 11, BODY)
        r(820, 364, 8, 8, "#FFC2B4", 2); t(834, 372, "Let go", 11, BODY)
    A("</svg>")
    (OUT / f"bg_{pg['key']}.svg").write_text("\n".join(o), encoding="utf-8")


for pg in PAGES: build(pg)
print("ok", [p["key"] for p in PAGES])
