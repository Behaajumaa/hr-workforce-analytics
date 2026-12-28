"""Generate the Power BI Project (PBIP: TMDL model + PBIR report) for Project 03 - HR Workforce Analytics,
design option E (HR platform).  Usage: python build_pbip_p03.py <out_dir> <background_dir>"""
import json, shutil, sys
from pathlib import Path

OUT, BGP = Path(sys.argv[1]), Path(sys.argv[2])   # BGP = folder with bg_<page>.png
CLEAN = r"D:\Desktop\Data Analysis Projects\03_HR_Workforce_Analytics\data\clean"
NAME = "HR Workforce Analytics"
SM, RP = OUT / f"{NAME}.SemanticModel", OUT / f"{NAME}.Report"
for _p in (OUT / f"{NAME}.pbip", SM, RP):
    if _p.is_dir(): shutil.rmtree(_p)
    elif _p.exists(): _p.unlink()
SCH = "https://developer.microsoft.com/json-schemas/fabric"
BG, SURF, LINE = "#F4F6F6", "#FFFFFF", "#E3E9E9"
INK, BODY, MUTED = "#192B32", "#4A5A60", "#87979B"
# Color Hunt palette 194350 / 9DBEB8 / FF8882 / FFC2B4 (deep teal, sage, coral, peach); *_TX = darker shades for small text
GREEN, BLUE, CORAL, AMBER, CORAL_LT = "#194350", "#9DBEB8", "#E8706A", "#B9694F", "#FFC2B4"
SAGE_TX, CORAL_TX = "#5E8F88", "#D45F59"


def w(p, content):
    p.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(content, str): content = json.dumps(content, indent=2, ensure_ascii=False)
    p.write_text(content, encoding="utf-8")


w(OUT / f"{NAME}.pbip", {"$schema": f"{SCH}/pbip/pbipProperties/1.0.0/schema.json", "version": "1.0",
                         "artifacts": [{"report": {"path": f"{NAME}.Report"}}], "settings": {"enableAutoRecovery": True}})

# ============================================================ semantic model (TMDL)
w(SM / "definition.pbism", {"$schema": f"{SCH}/item/semanticModel/definitionProperties/1.0.0/schema.json", "version": "4.2", "settings": {}})
w(SM / "definition/database.tmdl", "database\n\tcompatibilityLevel: 1567\n")
TABLES = ["Employees", "Department", "Position", "Manager", "'Recruitment Source'", "Month", "Year"]
w(SM / "definition/model.tmdl", "model Model\n\tculture: en-US\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tdiscourageImplicitMeasures\n"
  "\tsourceQueryCulture: en-US\n\tannotation __PBI_TimeIntelligenceEnabled = 0\n\n" + "".join(f"ref table {t}\n" for t in TABLES))   # no hidden auto date tables
S = "summarizeBy: none"


def csv_table(name, file, cols, measures=(), extra_steps="", last="Typed", calc=()):
    """cols: (name, tmdl dataType, M type, extra props)"""
    q = f"'{name}'" if " " in name else name
    types = ", ".join(f'{{"{c[0]}", {c[2]}}}' for c in cols)
    k = name.replace(" ", "")
    m = (f'let\n    {k}Raw = Csv.Document(File.Contents("{CLEAN}\\{file}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),\n'
         f'    {k}Promoted = Table.PromoteHeaders({k}Raw, [PromoteAllScalars=true]),\n'
         f'    {k}Selected = Table.SelectColumns({k}Promoted, {{{", ".join(chr(34) + c[0] + chr(34) for c in cols)}}}),\n'
         f'{extra_steps}'
         f'    {k}Typed = Table.TransformColumnTypes({k + ("Blanks" if extra_steps else "Selected")}, {{{types}}}, "en-US")\nin\n    {k}Typed')
    t = [f"table {q}", ""]
    for mn, expr, fmt, folder in measures:
        t += [f"\tmeasure '{mn}' = {expr}"] + ([f"\t\tformatString: {fmt}"] if fmt else []) + [f"\t\tdisplayFolder: {folder}", ""]
    for cn, dt, _, extra in cols:
        t += [f"\tcolumn '{cn}'", f"\t\tdataType: {dt}"] + ([f"\t\t{extra}"] if extra else []) + [f"\t\tsourceColumn: {cn}", ""]
    for cn, dt, expr, extra in calc:
        t += [f"\tcolumn '{cn}' = {expr}", f"\t\tdataType: {dt}", f"\t\t{extra}", ""]
    t += [f"\tpartition {q} = m", "\t\tmode: import", "\t\tsource ="] + ["\t\t\t\t" + l for l in m.split("\n")] + [""]
    w(SM / f"definition/tables/{name}.tmdl", "\n".join(t))


TX, I64, DT, NUM = "type text", "Int64.Type", "type date", "type number"
HIDE = "isHidden\n\t\t" + S
emp_cols = [
    ("EmpID", "int64", I64, S), ("EmployeeName", "string", TX, S), ("DeptID", "int64", I64, HIDE), ("PositionKey", "int64", I64, HIDE),
    ("ManagerKey", "int64", I64, HIDE), ("SourceKey", "int64", I64, HIDE), ("Sex", "string", TX, S), ("AgeAtSnapshot", "int64", I64, S), ("AgeGroup", "string", TX, "sortByColumn: 'Age Sort'\n\t\t" + S),
    ("Race", "string", TX, S), ("MaritalStatus", "string", TX, S),
    ("DateofHire", "dateTime", DT, "formatString: dd mmm yyyy\n\t\t" + S), ("DateofTermination", "dateTime", DT, "formatString: dd mmm yyyy\n\t\t" + S),
    ("HireYear", "int64", I64, S), ("TenureYears", "double", NUM, S), ("TenureGroup", "string", TX, "sortByColumn: 'Tenure Sort'\n\t\t" + S), ("Status", "string", TX, S),
    ("Left", "int64", I64, S), ("LeftVoluntarily", "int64", I64, S), ("TermReason", "string", TX, S), ("TermReasonGroup", "string", TX, S),
    ("Salary", "int64", I64, "formatString: \\$#,0\n\t\tsummarizeBy: sum"), ("SalaryBand", "string", TX, "sortByColumn: 'Salary Band Sort'\n\t\t" + S),
    ("PerformanceScore", "string", TX, "sortByColumn: 'Perf Sort'\n\t\t" + S), ("PerfScoreID", "int64", I64, S), ("Engagement", "double", NUM, S), ("EngagementBand", "string", TX, "sortByColumn: 'Engagement Sort'\n\t\t" + S),
    ("EmpSatisfaction", "int64", I64, S), ("SpecialProjectsCount", "int64", I64, S), ("DaysLateLast30", "int64", I64, S), ("Absences", "int64", I64, S),
]
blanks = '    EmployeesBlanks = Table.ReplaceValue(EmployeesSelected, "", null, Replacer.ReplaceValue, {"DateofTermination"}),\n'

Y = "SELECTEDVALUE('Year'[Year], 2018)"
HC_AT = lambda d: f"COUNTROWS(FILTER(Employees, Employees[DateofHire] <= {d} && (ISBLANK(Employees[DateofTermination]) || Employees[DateofTermination] > {d})))"
HIRES_IN = lambda y: f"COUNTROWS(FILTER(Employees, YEAR(Employees[DateofHire]) = {y}))"
EXITS_IN = lambda y: f"COUNTROWS(FILTER(Employees, NOT ISBLANK(Employees[DateofTermination]) && YEAR(Employees[DateofTermination]) = {y}))"
AVG_HC = lambda y: f"AVERAGEX(FILTER(ALL('Month'), YEAR('Month'[MonthEnd]) = {y}), [Headcount Month])"
measures = [
    ("Employees Ever", "COUNTROWS(Employees)", "#,0", "Core"),
    ("Active Employees", "CALCULATE(COUNTROWS(Employees), Employees[Left] = 0)", "#,0", "Core"),
    ("Leavers", "CALCULATE(COUNTROWS(Employees), Employees[Left] = 1)", "#,0", "Core"),
    ("Left By Choice", "CALCULATE(COUNTROWS(Employees), Employees[Left] = 1, Employees[LeftVoluntarily] = 1)", "#,0", "Core"),
    ("Let Go", "CALCULATE(COUNTROWS(Employees), Employees[Left] = 1, Employees[LeftVoluntarily] = 0)", "#,0", "Core"),
    ("Turnover", "DIVIDE([Leavers] + 0, [Employees Ever])", "0%", "Core"),
    ("Median Salary", "CALCULATE(MEDIAN(Employees[Salary]), Employees[Left] = 0)", "\\$#,0", "Core"),
    ("Engagement Avg", "CALCULATE(AVERAGE(Employees[Engagement]), Employees[Left] = 0)", "0.0", "Core"),
    ("Absence Days Avg", "CALCULATE(AVERAGE(Employees[Absences]), Employees[Left] = 0)", "0.0", "Core"),
    ("Headcount Month", f"VAR d = MAX('Month'[MonthEnd]) RETURN {HC_AT('d')}", "#,0", "Time"),
    ("Selected Year", Y, "0", "Time"),
    ("Headcount End Of Year", f"VAR y = {Y} VAR d = DATE(y, 12, 31) RETURN {HC_AT('d')}", "#,0", "Time"),
    ("Headcount End Of Prior Year", f"VAR y = {Y} - 1 VAR d = DATE(y, 12, 31) RETURN {HC_AT('d')}", "#,0", "Time"),
    ("Hires In Year", f"VAR y = {Y} RETURN {HIRES_IN('y')} + 0", "#,0", "Time"),
    ("Hires In Prior Year", f"VAR y = {Y} - 1 RETURN {HIRES_IN('y')} + 0", "#,0", "Time"),
    ("Exits In Year", f"VAR y = {Y} RETURN {EXITS_IN('y')} + 0", "#,0", "Time"),
    ("Exits In Prior Year", f"VAR y = {Y} - 1 RETURN {EXITS_IN('y')} + 0", "#,0", "Time"),
    ("Turnover Rate Year", f"VAR y = {Y} RETURN DIVIDE([Exits In Year], {AVG_HC('y')})", "0.0%", "Time"),
    ("Turnover Rate Prior Year", f"VAR y = {Y} - 1 RETURN DIVIDE([Exits In Prior Year], {AVG_HC('y')})", "0.0%", "Time"),
    ("Leavers Top Reasons", 'VAR r = [Leavers] VAR rk = RANKX(FILTER(ALLSELECTED(Employees[TermReason]), Employees[TermReason] <> "Still employed"), [Leavers], , DESC, Dense) '
                            'RETURN IF(SELECTEDVALUE(Employees[TermReason]) <> "Still employed" && rk <= 6, r)', "#,0", "Exits"),
    ("Color Reason", f'VAR mx = MAXX(FILTER(ALLSELECTED(Employees[TermReason]), Employees[TermReason] <> "Still employed"), [Leavers]) RETURN IF([Leavers] = mx, "{CORAL}", "{CORAL_LT}")', "", "Colors"),
    ("Color Turnover", f'VAR t = [Turnover] RETURN IF(t >= 0.45, "{CORAL_TX}", IF(t >= 0.2, "{AMBER}", "{GREEN}"))', "", "Colors"),
    ("Color Turnover Dept", f'VAR t = [Turnover] RETURN IF(t >= 0.35, "{CORAL}", "{GREEN}")', "", "Colors"),
    ("Color Turnover Dept Text", f'VAR t = [Turnover] RETURN IF(t >= 0.35, "{CORAL_TX}", "{GREEN}")', "", "Colors"),
    # text cards
    ("Text Subtitle", 'IF(ISFILTERED(Department[Department]), CONCATENATEX(VALUES(Department[Department]), Department[Department], ", "), "All departments") & " · snapshot 28 Feb 2019"', "", "Text"),
    ("Label Employees", '"Employees at end of " & ' + Y, "", "Text"),
    ("Label Hires", '"New hires in " & ' + Y, "", "Text"),
    ("Label Exits", '"Exits in " & ' + Y, "", "Text"),
    ("Label Turnover", '"Turnover rate " & ' + Y, "", "Text"),
    ("KPI Employees", 'FORMAT([Headcount End Of Year], "#,0")', "", "Text"),
    ("KPI Hires", 'FORMAT([Hires In Year], "#,0")', "", "Text"),
    ("KPI Exits", 'FORMAT([Exits In Year], "#,0")', "", "Text"),
    ("KPI Turnover", 'FORMAT([Turnover Rate Year], "0.0%")', "", "Text"),
    ("Delta Employees", f'FORMAT([Headcount End Of Year] - [Headcount End Of Prior Year], "+#,0;-#,0;0") & " vs end of " & ({Y} - 1)', "", "Text"),
    ("Delta Hires", f'FORMAT([Hires In Prior Year], "#,0") & " in " & ({Y} - 1)', "", "Text"),
    ("Delta Exits", f'FORMAT([Exits In Prior Year], "#,0") & " in " & ({Y} - 1)', "", "Text"),
    ("Delta Turnover", f'FORMAT([Turnover Rate Prior Year], "0.0%") & " in " & ({Y} - 1)', "", "Text"),
    ("Text Peak", "VAR t = ADDCOLUMNS(ALL('Month'), \"@h\", [Headcount Month]) VAR mx = MAXX(t, [@h]) VAR m = MINX(FILTER(t, [@h] = mx), 'Month'[MonthEnd]) "
                  'RETURN "Peak " & FORMAT(mx, "#,0") & " · " & FORMAT(m, "mmm yyyy")', "", "Text"),
    ("KPI Leavers", 'FORMAT([Leavers], "#,0")', "", "Text"),
    ("KPI Left By Choice", 'FORMAT([Left By Choice], "#,0")', "", "Text"),
    ("KPI Let Go", 'FORMAT([Let Go] + 0, "#,0")', "", "Text"),
    ("Headcount Since 2011", "IF(MAX('Month'[MonthStart]) >= DATE(2011, 1, 1), [Headcount Month])", "#,0", "Time"),
    ("Peak Month End", "VAR t = ADDCOLUMNS(FILTER(ALL('Month'), 'Month'[MonthStart] >= DATE(2011, 1, 1)), \"@h\", [Headcount Month]) VAR mx = MAXX(t, [@h]) RETURN MINX(FILTER(t, [@h] = mx), 'Month'[MonthEnd])", "dd mmm yyyy", "Time"),
    ("Headcount Growth", "VAR d = MAX('Month'[MonthEnd]) RETURN IF(MAX('Month'[MonthStart]) >= DATE(2011, 1, 1) && d <= [Peak Month End], [Headcount Month])", "#,0", "Time"),
    ("Headcount Decline", "VAR d = MAX('Month'[MonthEnd]) RETURN IF(d >= [Peak Month End], [Headcount Month])", "#,0", "Time"),
    ("Headcount Markers", "VAR d = MAX('Month'[MonthEnd]) RETURN IF(d = [Peak Month End] || d = CALCULATE(MAX('Month'[MonthEnd]), ALL('Month')), [Headcount Month])", "#,0", "Time"),
    ("Title Headcount", "VAR t = ADDCOLUMNS(FILTER(ALL('Month'), 'Month'[MonthStart] >= DATE(2011, 1, 1)), \"@h\", [Headcount Month]) VAR mx = MAXX(t, [@h]) VAR pd = MINX(FILTER(t, [@h] = mx), 'Month'[MonthEnd]) VAR ld = CALCULATE(MAX('Month'[MonthEnd]), ALL('Month')) VAR now = CALCULATE([Headcount Month], 'Month'[MonthEnd] = ld) VAR chg = DIVIDE(now - mx, mx) "
                        "RETURN IF(pd = ld || chg > -0.005, \"Headcount is at its highest level\", \"Down \" & FORMAT(-chg, \"0%\") & \" since the \" & FORMAT(pd, \"mmmm yyyy\") & \" peak\")", "", "Text"),
    # people
    ("Women Share", 'DIVIDE(CALCULATE([Active Employees], Employees[Sex] = "Female"), [Active Employees])', "0%", "People"),
    ("Avg Tenure Active", "CALCULATE(AVERAGE(Employees[TenureYears]), Employees[Left] = 0)", "0.0", "People"),
    ("Avg Age Active", "CALCULATE(AVERAGE(Employees[AgeAtSnapshot]), Employees[Left] = 0)", "0", "People"),
    ("KPI Active", 'FORMAT([Active Employees], "#,0")', "", "Text"),
    ("KPI Women", 'FORMAT([Women Share], "0%")', "", "Text"),
    ("KPI Avg Tenure", 'FORMAT([Avg Tenure Active], "0.0")', "", "Text"),
    ("KPI Avg Age", 'FORMAT([Avg Age Active], "0")', "", "Text"),
    # talent flow
    ("Hires Since 2016", "CALCULATE([Employees Ever], Employees[HireYear] >= 2016) + 0", "#,0", "Flow"),
    ("Hires Period", "IF(MAX('Month'[Year]) <= 2018, VAR s = MIN('Month'[MonthStart]) VAR e = MAX('Month'[MonthEnd]) RETURN COUNTROWS(FILTER(Employees, Employees[DateofHire] >= s && Employees[DateofHire] <= e)) + 0)", "#,0", "Flow"),
    ("Exits Period", "IF(MAX('Month'[Year]) <= 2018, VAR s = MIN('Month'[MonthStart]) VAR e = MAX('Month'[MonthEnd]) RETURN COUNTROWS(FILTER(Employees, NOT ISBLANK(Employees[DateofTermination]) && Employees[DateofTermination] >= s && Employees[DateofTermination] <= e)) + 0)", "#,0", "Flow"),
    ("Headcount Period End", "IF(MAX('Month'[Year]) <= 2018, [Headcount Month])", "#,0", "Flow"),
    ("Exceeds Share", "DIVIDE(CALCULATE(COUNTROWS(Employees), Employees[PerfScoreID] = 4), [Employees Ever])", "0%", "Flow"),
    ("KPI Hires Total", 'FORMAT([Employees Ever], "#,0")', "", "Text"),
    ("KPI Exits Total", 'FORMAT([Leavers] + 0, "#,0")', "", "Text"),
    ("KPI Peak Hire Year", 'VAR t = ADDCOLUMNS(VALUES(Employees[HireYear]), "@n", [Employees Ever]) VAR tp = TOPN(1, t, [@n], DESC, Employees[HireYear], ASC) RETURN MAXX(tp, Employees[HireYear]) & " · " & FORMAT(MAXX(tp, [@n]), "#,0")', "", "Text"),
    ("KPI Hires Since 2016", 'FORMAT([Hires Since 2016], "#,0")', "", "Text"),
    # retention
    ("Median Stay Leavers", "CALCULATE(MEDIAN(Employees[TenureYears]), Employees[Left] = 1)", "0.0", "Retention"),
    ("KPI Turnover All", 'FORMAT([Turnover] + 0, "0%")', "", "Text"),
    ("KPI Median Stay", 'FORMAT([Median Stay Leavers], "0.0")', "", "Text"),
    # pay & performance
    ("Women Pay Ratio", 'DIVIDE(CALCULATE([Median Salary], Employees[Sex] = "Female"), CALCULATE([Median Salary], Employees[Sex] = "Male"))', "0%", "Pay"),
    ("Meet Or Exceed Share", "DIVIDE(CALCULATE([Active Employees], Employees[PerfScoreID] >= 3), [Active Employees])", "0%", "Pay"),
    ("Engagement All", "AVERAGE(Employees[Engagement])", "0.0", "Pay"),
    ("Satisfaction All", "AVERAGE(Employees[EmpSatisfaction])", "0.0", "Pay"),
    ("Absences All", "AVERAGE(Employees[Absences])", "0.0", "Pay"),
    ("Perf Score Avg", "AVERAGE(Employees[PerfScoreID])", "0.0", "Pay"),
    ("Median Salary Chart", 'IF(SELECTEDVALUE(Department[Department]) <> "Executive Office", [Median Salary])', "\\$#,0", "Pay"),
    ("KPI Median Salary", 'FORMAT([Median Salary], "$#,0")', "", "Text"),
    ("KPI Women Pay", 'FORMAT([Women Pay Ratio], "0%")', "", "Text"),
    ("KPI Meet Or Exceed", 'FORMAT([Meet Or Exceed Share], "0%")', "", "Text"),
    ("KPI Engagement", 'FORMAT([Engagement Avg], "0.00")', "", "Text"),
]
CALC = [
    ("Age Sort", "int64", 'VAR a = Employees[AgeAtSnapshot] RETURN IF(a <= 29, 1, IF(a <= 39, 2, IF(a <= 49, 3, IF(a <= 59, 4, 5))))', HIDE),
    ("Tenure Sort", "int64", 'VAR t = Employees[TenureYears] RETURN IF(t <= 1, 1, IF(t <= 3, 2, IF(t <= 5, 3, IF(t <= 8, 4, 5))))', HIDE),
    ("Salary Band Sort", "int64", 'VAR v = Employees[Salary] RETURN IF(v <= 55000, 1, IF(v <= 65000, 2, IF(v <= 80000, 3, IF(v <= 100000, 4, 5))))', HIDE),
    ("Perf Sort", "int64", "5 - Employees[PerfScoreID]", HIDE),
    ("Engagement Sort", "int64", 'VAR e = Employees[Engagement] RETURN IF(e < 3, 1, IF(e < 4, 2, IF(e < 4.5, 3, 4)))', HIDE),
    ("Late Status", "string", 'IF(Employees[DaysLateLast30] > 0, "Late in last 30 days", "On time")', S),
]
csv_table("Employees", "fact_employee.csv", emp_cols, measures, blanks, calc=CALC)
csv_table("Department", "dim_department.csv", [("DeptID", "int64", I64, HIDE), ("Department", "string", TX, S)])
csv_table("Position", "dim_position.csv", [("PositionKey", "int64", I64, HIDE), ("Position", "string", TX, S), ("Department", "string", TX, HIDE)])
csv_table("Manager", "dim_manager.csv", [("ManagerKey", "int64", I64, HIDE), ("ManagerName", "string", TX, S)])
csv_table("Recruitment Source", "dim_recruitment_source.csv", [("SourceKey", "int64", I64, HIDE), ("RecruitmentSource", "string", TX, S), ("SourceType", "string", TX, S)])
w(SM / "definition/tables/Month.tmdl", "\n".join([
    "table Month", "",
    "\tcolumn MonthStart", "\t\tdataType: dateTime", "\t\tformatString: mmm yyyy", "\t\tsummarizeBy: none", "\t\tsourceColumn: [MonthStart]", "",
    "\tcolumn MonthEnd", "\t\tdataType: dateTime", "\t\tformatString: dd mmm yyyy", "\t\tisHidden", "\t\tsummarizeBy: none", "\t\tsourceColumn: [MonthEnd]", "",
    "\tcolumn Year", "\t\tdataType: int64", "\t\tformatString: 0", "\t\tsummarizeBy: none", "\t\tsourceColumn: [Year]", "",
    "\tpartition Month = calculated", "\t\tmode: import",
    '\t\tsource = SELECTCOLUMNS(GENERATESERIES(0, 157, 1), "MonthStart", EDATE(DATE(2006, 1, 1), [Value]), "MonthEnd", EOMONTH(DATE(2006, 1, 1), [Value]), "Year", YEAR(EDATE(DATE(2006, 1, 1), [Value])))', ""]))
w(SM / "definition/tables/Year.tmdl", "\n".join([
    "table Year", "",
    "\tcolumn Year", "\t\tdataType: int64", "\t\tformatString: 0", "\t\tsummarizeBy: none", "\t\tsourceColumn: [Year]", "",
    "\tpartition Year = calculated", "\t\tmode: import",
    '\t\tsource = DATATABLE("Year", INTEGER, {{2015}, {2016}, {2017}, {2018}})', ""]))
rels = [("Department", "DeptID"), ("Position", "PositionKey"), ("Manager", "ManagerKey"), ("'Recruitment Source'", "SourceKey")]
w(SM / "definition/relationships.tmdl", "\n".join(
    f"relationship Employees_{d.strip(chr(39)).replace(' ', '')}\n\tfromColumn: Employees.{k}\n\ttoColumn: {d}.{k}\n" for d, k in rels))

# ============================================================ report (PBIR) - five pages
sys.path.insert(0, str(Path(__file__).parent))
from p03_pages import PAGES, GRID, TILE_X, ICON_Y
D = RP / "definition"
w(RP / "definition.pbir", {"$schema": f"{SCH}/item/report/definitionProperties/1.0.0/schema.json",
                           "version": "4.0", "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}}})
THEME = "HRPlatform.json"
w(RP / f"StaticResources/RegisteredResources/{THEME}", {
    "name": "HR Platform - Teal Coral", "dataColors": [GREEN, BLUE, CORAL, AMBER, CORAL_LT, "#5E8F88", "#C9DCD8", MUTED],
    "foreground": INK, "foregroundNeutralSecondary": MUTED, "background": SURF, "backgroundLight": BG, "tableAccent": GREEN,
    "good": GREEN, "bad": CORAL, "neutral": AMBER,
    "textClasses": {"title": {"fontSize": 11, "fontFace": "Segoe UI Semibold", "color": INK},
                    "label": {"fontSize": 9, "fontFace": "Segoe UI", "color": MUTED}},
    "visualStyles": {"*": {"*": {"background": [{"show": False}], "border": [{"show": False}], "dropShadow": [{"show": False}],
                                 "visualHeader": [{"show": False}], "title": [{"show": False}]}}}})
BGN = {}
for pg in PAGES:
    BGN[pg["key"]] = f"hr_bg_{pg['key']}.png"
    shutil.copy(BGP / f"bg_{pg['key']}.png", RP / f"StaticResources/RegisteredResources/{BGN[pg['key']]}")
w(D / "version.json", {"$schema": f"{SCH}/item/report/definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
w(D / "report.json", {
    "$schema": f"{SCH}/item/report/definition/report/1.2.0/schema.json",
    "themeCollection": {"customTheme": {"name": THEME, "reportVersionAtImport": "5.61", "type": "RegisteredResources"}},
    "resourcePackages": [{"name": "RegisteredResources", "type": "RegisteredResources",
                          "items": [{"name": THEME, "path": THEME, "type": "CustomTheme"}] + [{"name": n, "path": n, "type": "Image"} for n in BGN.values()]}],
    "layoutOptimization": "None", "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarized"}})
w(D / "pages/pages.json", {"$schema": f"{SCH}/item/report/definition/pagesMetadata/1.0.0/schema.json",
                           "pageOrder": [p["key"] for p in PAGES], "activePageName": PAGES[0]["key"]})
L = lambda v: {"expr": {"Literal": {"Value": v}}}
LV = lambda v: {"Literal": {"Value": v}}
E = "Employees"
def col(prop, entity=E): return {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}
def mea(prop): return {"Measure": {"Expression": {"SourceRef": {"Entity": E}}, "Property": prop}}
def proj(f, name=None):
    e = list(f.values())[0]; ent = e["Expression"]["SourceRef"]["Entity"]; p = e["Property"]
    d = {"field": f, "queryRef": f"{ent}.{p}", "nativeQueryRef": p}
    if name: d["displayName"] = name
    return d
color = lambda h: {"solid": {"color": L(f"'{h}'")}}
mcolor = lambda m: {"solid": {"color": {"expr": mea(m)}}}
off = lambda: [{"properties": {"show": L("false")}}]
sel = lambda d: {"selector": {"id": "default"}, **d}
ALL = {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}
FONT = {False: "'''Segoe UI'', wf_segoe-ui_normal, helvetica, arial, sans-serif'",
        True: "'''Segoe UI Semibold'', wf_segoe-ui_semibold, helvetica, arial, sans-serif'"}
NOPAD = {"padding": [{"properties": {"top": L("0D"), "bottom": L("0D"), "left": L("0D"), "right": L("0D")}}]}
SEX_COLORS = [{"properties": {"fill": color(c)}, "selector": {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0, "Left": col("Sex"), "Right": LV(f"'{v}'")}}}]}}
              for v, c in (("Female", GREEN), ("Male", BLUE))]
LEGEND = [{"properties": {"show": L("true"), "position": L("'TopRight'"), "labelColor": color(BODY), "fontSize": L("8D"), "showTitle": L("false")}}]
CAT = lambda **kw: [{"properties": {"show": L("true"), "showAxisTitle": L("false"), "gridlineShow": L("false"), "labelColor": color(BODY), "fontSize": L("8D"),
                                     "innerPadding": L("25L"), "preferredCategoryWidth": L("14D"), **kw}}]
VAL_OFF = [{"properties": {"show": L("false"), "gridlineShow": L("false"), "start": L("0D")}}]
LABELS = lambda fmt=None: [{"properties": {"show": L("true"), "color": color(INK), "fontSize": L("8D"), "labelPrecision": L("0D"),
                                          **({"labelDisplayUnits": L("1000D")} if fmt else {})}}]


class Page:
    def __init__(s, pg):
        s.pg, s.key, s.z = pg, pg["key"], 0
        w(D / f"pages/{s.key}/page.json", {
            "$schema": f"{SCH}/item/report/definition/page/1.3.0/schema.json", "name": s.key, "displayName": pg["name"],
            "displayOption": "FitToPage", "height": 720, "width": 1280,
            "objects": {"background": [{"properties": {"image": {"image": {"name": L(f"'{BGN[s.key]}'"),
                            "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": BGN[s.key]}}},
                            "scaling": L("'Fit'")}}, "transparency": L("0D")}}],
                        "outspace": [{"properties": {"color": {"solid": {"color": L(f"'{BG}'")}}}}]}})

    def visual(s, name, vtype, x, y, wd, ht, roles=None, objects=None, sort=None, container=None, names=None, extra=None):
        s.z += 1000
        v = {"visualType": vtype, "drillFilterOtherVisuals": True}
        names = names or {}
        if roles: v["query"] = {"queryState": {r: {"projections": [proj(f, names.get(list(f.values())[0]["Property"])) for f in fs]} for r, fs in roles.items()}}
        if sort: v["query"]["sortDefinition"] = {"sort": [{"field": sort[0], "direction": sort[1]}], "isDefaultSort": False}
        if objects: v["objects"] = objects
        if container: v["visualContainerObjects"] = container
        if extra: v.update(extra)
        w(D / f"pages/{s.key}/visuals/{name}/visual.json", {
            "$schema": f"{SCH}/item/report/definition/visualContainer/1.3.0/schema.json",
            "name": name, "position": {"x": round(x), "y": round(y), "z": s.z, "height": round(ht), "width": round(wd), "tabOrder": s.z}, "visual": v})

    def text(s, name, measure, x, y, wd, ht, size, fg, align="left", bold=False):
        s.visual(name, "cardVisual", x, y, wd, ht, {"Data": [mea(measure)]},
                 objects={"outline": [sel({"properties": {"show": L("false")}})], "divider": [sel({"properties": {"show": L("false")}})],
                          "fillCustom": [{"properties": {"show": L("false")}}], "label": [sel({"properties": {"show": L("false")}})],
                          "padding": [sel({"properties": {"paddingIndividual": L("true"), "topMargin": L("0D"), "bottomMargin": L("0D"),
                                                          "leftMargin": L("0D"), "rightMargin": L("0D")}})],
                          "value": [sel({"properties": {"fontSize": L(f"{size}D"), "fontColor": color(fg), "fontFamily": L(FONT[bold]),
                                                        "horizontalAlignment": L(f"'{align}'"), "labelDisplayUnits": L("1D")}})]},
                 container=NOPAD)

    def chrome(s):
        """header subtitle, synced department dropdown, sidebar page buttons"""
        s.text("header_subtitle", "Text Subtitle", 96, 56, 560, 18, 9, MUTED)
        dx = 676 if s.pg.get("year_pills") else 1028
        s.visual("slicer_department", "slicer", dx + 96, 33, 126, 26, {"Values": [col("Department", "Department")]},
                 objects={"data": [{"properties": {"mode": L("'Dropdown'")}}], "header": off(),
                          "items": [{"properties": {"fontColor": color(INK), "textSize": L("9D"), "background": color(SURF), "outline": L("'None'"), "fontFamily": L(FONT[True])}}],
                          "selection": [{"properties": {"selectAllCheckboxEnabled": L("true"), "singleSelect": L("false")}}]},
                 container={**NOPAD, "background": off(), "border": off()},
                 extra={"syncGroup": {"groupName": "Department", "fieldChanges": True, "filterChanges": True}})
        STATES = ("default", "hover", "press", "selected")
        for target in PAGES:
            if target["key"] == s.key: continue
            cy = ICON_Y[target["icon"]]
            s.visual(f"nav_{target['key']}", "actionButton", 16, cy - 20, 40, 40,
                     objects={"icon": [{"selector": {"id": st}, "properties": {"shapeType": L("'blank'")}} for st in STATES],
                              "fill": [{"selector": {"id": "default"}, "properties": {"show": L("false")}},
                                       {"selector": {"id": "hover"}, "properties": {"show": L("true"), "fillColor": color("#ECF0F0"), "transparency": L("40D")}},
                                       {"selector": {"id": "press"}, "properties": {"show": L("true"), "fillColor": color("#E5EEEE"), "transparency": L("0D")}}],
                              "outline": [{"selector": {"id": st}, "properties": {"show": L("true"), "lineColor": color(SURF), "transparency": L("100D"), "weight": L("0D")}} for st in STATES],
                              "text": [{"selector": {"id": st}, "properties": {"show": L("false")}} for st in STATES],
                              "shape": [{"properties": {"tileShape": L("'rectangleRoundedByPixel'"), "rectangleRoundedCurve": L("10L")}}]},
                     container={"visualLink": [{"properties": {"show": L("true"), "type": L("'PageNavigation'"),
                                                               "navigationSection": L(f"'{target['key']}'"), "tooltip": L(f"'{target['name']}'")}}],
                                "border": off(), "background": off()})

    def tiles(s, measures):
        for i, m in enumerate(measures):
            s.text(f"kpi_value_{i+1}", m, TILE_X[i] + 18, 130, 220, 42, 25, INK, bold=True)

    def box(s, k, top=60, pad=12, bottom=10):
        x, y, wd, ht = GRID[k]
        return x + pad, y + top, wd - 2 * pad, ht - top - bottom

    # ---- chart helpers
    def bars(s, name, k, cat, measure, fill, vtype="clusteredBarChart", sort=None, cat_kw=None, series=None, legend=False, fmt=None, top=60):
        x, y, wd, ht = s.box(k, top)
        roles = {"Category": [cat], "Y": [mea(measure)]}
        if series: roles["Series"] = [series]
        dp = SEX_COLORS if series is not None else ([{"properties": {"fill": mcolor(fill[1:])}, "selector": ALL}] if fill.startswith("=") else [{"properties": {"fill": color(fill)}}])
        s.visual(name, vtype, x, y, wd, ht, roles,
                 objects={"dataPoint": dp, "labels": LABELS(fmt), "valueAxis": VAL_OFF, "legend": LEGEND if legend else off(),
                          "categoryAxis": CAT(**(cat_kw or {}))}, sort=sort)

    def table(s, name, k, fields, names, widths, color_measure=None, sort=None, top=56):
        qref = lambda f: (lambda e: f'{e["Expression"]["SourceRef"]["Entity"]}.{e["Property"]}')(list(f.values())[0])
        x, y, wd, ht = s.box(k, top, 16, 8)
        vals = [{"properties": {"fontColor": color(INK), "fontSize": L("8.5D"), "backColor": color(SURF), "backColorSecondary": color(SURF),
                                "fontColorSecondary": color(INK), "outline": L("'None'")}}]
        if color_measure:
            vals.append({"properties": {"fontColor": mcolor(color_measure), "fontFamily": L(FONT[True])},
                         "selector": {**ALL, "metadata": "Employees.Turnover"}})
        s.visual(name, "tableEx", x, y, wd, ht, {"Values": fields}, names=names,
                 objects={"columnHeaders": [{"properties": {"fontColor": color(MUTED), "fontSize": L("8D"), "backColor": color(SURF),
                                                            "fontFamily": L(FONT[False]), "outline": L("'BottomOnly'"), "outlineColor": color(LINE)}}],
                          "values": vals,
                          # first column (the names) left-aligned, every other column centred; header and values alike
                          "columnFormatting": [{"properties": {"alignment": L("'Left'" if i == 0 else "'Center'"), "styleHeader": L("true"), "styleValues": L("true")},
                                                "selector": {"metadata": qref(f)}} for i, f in enumerate(fields)],
                          "grid": [{"properties": {"gridHorizontal": L("true"), "gridHorizontalColor": color("#EEF2F2"), "gridVertical": L("false"),
                                                   "rowPadding": L("1D"), "outlineColor": color(SURF)}}],
                          "total": [{"properties": {"totals": L("false")}}],
                          "columnWidth": [{"properties": {"value": L(f"{wv}D")}, "selector": {"metadata": m}} for m, wv in widths.items()]},
                 sort=sort)

    def donut(s, name, k, cat, measure, colors, wd=150):
        x, y, _, ht = s.box(k, 56)
        s.visual(name, "donutChart", x, y, GRID[k][2] - 24, ht, {"Category": [cat], "Y": [mea(measure)]},
                 objects={"legend": [{"properties": {"show": L("true"), "position": L("'Right'"), "labelColor": color(BODY), "fontSize": L("8D"), "showTitle": L("false")}}],
                          "labels": [{"properties": {"show": L("true"), "labelStyle": L("'Data value'"), "color": color(INK), "fontSize": L("8D")}}],
                          "slices": [{"properties": {"innerRadiusRatio": L("62L")}}],
                          "dataPoint": [{"properties": {"fill": color(c)}, "selector": {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0, "Left": cat, "Right": LV(f"'{v}'")}}}]}}
                                        for v, c in colors.items()]})


# ================================================================ page 1: overview (as approved)
P = Page(PAGES[0]); P.chrome()
P.visual("slicer_year", "advancedSlicerVisual", 922, 30, 332, 32, {"Values": [col("Year", "Year")]},
         objects={"general": [{"properties": {"filter": {"filter": {"Version": 2, "From": [{"Name": "y", "Entity": "Year", "Type": 0}],
                      "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "y"}}, "Property": "Year"}}],
                                                      "Values": [[LV("2018L")]]}}}]}}}}],
                  "selection": [{"properties": {"singleSelect": L("true"), "selectAllCheckboxEnabled": L("false"), "strictSingleSelect": L("true")}}],
                  "layout": [{"properties": {"rowCount": L("1L"), "columnCount": L("4L"), "cellPadding": L("2L")}}],
                  "shapeCustomRectangle": [sel({"properties": {"tileShape": L("'rectangleRoundedByPixel'"), "rectangleRoundedCurve": L("8L")}})],
                  "outline": [sel({"properties": {"show": L("false")}}),
                              {"selector": {"id": "selection:selected"}, "properties": {"show": L("true"), "lineColor": color(LINE)}}],
                  "fillCustom": [sel({"properties": {"show": L("true"), "fillColor": color("#EAEFEF"), "transparency": L("0D")}}),
                                 {"selector": {"id": "selection:selected"}, "properties": {"fillColor": color(SURF)}}],
                  "value": [sel({"properties": {"horizontalAlignment": L("'center'"), "fontSize": L("9D"), "fontColor": color(MUTED),
                                                "fontFamily": L(FONT[True]), "labelDisplayUnits": L("1D")}}),
                            {"selector": {"id": "selection:selected"}, "properties": {"fontColor": color(INK)}}],
                  "padding": [sel({"properties": {"paddingSelection": L("'Custom'")}})]},
         sort=(col("Year", "Year"), "Ascending"), container=NOPAD)
kpis = [("Label Employees", "KPI Employees", "Delta Employees", GREEN), ("Label Hires", "KPI Hires", "Delta Hires", SAGE_TX),
        ("Label Exits", "KPI Exits", "Delta Exits", CORAL_TX), ("Label Turnover", "KPI Turnover", "Delta Turnover", AMBER)]
for i, (lab, val, dlt, ac) in enumerate(kpis):
    x = TILE_X[i]
    P.text(f"kpi_label_{i+1}", lab, x + 20, 109, 200, 18, 9, BODY, bold=True)
    P.text(f"kpi_value_{i+1}", val, x + 18, 130, 220, 42, 25, INK, bold=True)
    P.text(f"kpi_delta_{i+1}", dlt, x + 20, 171, 240, 20, 8, ac, bold=True)
# headcount story: dynamic headline, growth (teal) and decline (coral) chapters, peak and today labelled
P.text("trend_title", "Title Headcount", 116, 221, 380, 22, 10.5, INK, bold=True)
SER = {"Employees.Headcount Growth": GREEN, "Employees.Headcount Decline": CORAL, "Employees.Headcount Markers": INK}
P.visual("trend_area", "areaChart", 108, 266, 524, 174,
         {"Category": [col("MonthStart", "Month")], "Y": [mea("Headcount Growth"), mea("Headcount Decline"), mea("Headcount Markers")]},
         names={"Headcount Growth": "Growing", "Headcount Decline": "Shrinking", "Headcount Markers": "Headcount"},
         objects={"dataPoint": [{"properties": {"fill": color(c)}, "selector": {"metadata": m}} for m, c in SER.items()]
                               + [{"properties": {"transparency": L("85D")}}],   # light shaded area
                  "lineStyles": [{"properties": {"strokeWidth": L("2L"), "showMarker": L("false"), "lineChartType": L("'smooth'")}},
                                 {"properties": {"strokeWidth": L("0L"), "showMarker": L("true"), "markerShape": L("'circle'"), "markerSize": L("5L"),
                                                 "markerColor": color(INK), "areaShow": L("false"), "strokeShow": L("false")},
                                  "selector": {"metadata": "Employees.Headcount Markers"}}],
                  "legend": off(),
                  "labels": [{"properties": {"show": L("true"), "color": color(INK), "fontSize": L("9D"), "labelPosition": L("'Above'")}},
                             {"properties": {"showSeries": L("false")}, "selector": {"metadata": "Employees.Headcount Growth"}},
                             {"properties": {"showSeries": L("false")}, "selector": {"metadata": "Employees.Headcount Decline"}}],
                  "categoryAxis": [{"properties": {"show": L("true"), "showAxisTitle": L("false"), "gridlineShow": L("false"), "labelColor": color(MUTED), "fontSize": L("8D")}}],
                  "valueAxis": [{"properties": {"show": L("false"), "showAxisTitle": L("false"), "start": L("0D"), "end": L("290D"), "gridlineShow": L("false")}}]},
         sort=(col("MonthStart", "Month"), "Ascending"))
P.visual("exits_donut", "donutChart", 672, 266, 140, 164, {"Y": [mea("Left By Choice"), mea("Let Go")]},
         objects={"legend": off(), "labels": off(), "slices": [{"properties": {"innerRadiusRatio": L("72L")}}],
                  "dataPoint": [{"properties": {"fill": color(CORAL)}, "selector": {"metadata": "Employees.Left By Choice"}},
                                {"properties": {"fill": color(CORAL_LT)}, "selector": {"metadata": "Employees.Let Go"}}]})
P.text("exits_total", "KPI Leavers", 702, 334, 80, 28, 16, INK, "center", True)
P.text("exits_choice", "KPI Left By Choice", 834, 326, 90, 26, 15, INK, bold=True)
P.text("exits_letgo", "KPI Let Go", 834, 378, 90, 26, 15, INK, bold=True)
P.visual("reasons_bars", "clusteredBarChart", 976, 262, 270, 178, {"Category": [col("TermReason")], "Y": [mea("Leavers Top Reasons")]},
         objects={"dataPoint": [{"properties": {"fill": mcolor("Color Reason")}, "selector": ALL}], "labels": LABELS(), "valueAxis": VAL_OFF,
                  "categoryAxis": CAT(innerPadding=L("40L"), maxMarginFactor=L("40L")), "legend": off()},
         sort=(mea("Leavers Top Reasons"), "Descending"))
P.table("dept_table", "r3a", [col("Department", "Department"), mea("Active Employees"), mea("Turnover"), mea("Median Salary"), mea("Engagement Avg"), mea("Absence Days Avg")],
        {"Active Employees": "Employees", "Median Salary": "Median salary", "Engagement Avg": "Engagement", "Absence Days Avg": "Absence days"},
        {"Department.Department": 168, "Employees.Active Employees": 84, "Employees.Turnover": 84, "Employees.Median Salary": 104,
         "Employees.Engagement Avg": 96, "Employees.Absence Days Avg": 100}, "Color Turnover Dept Text", sort=(mea("Active Employees"), "Descending"))
P.table("source_table", "r3b", [col("RecruitmentSource", "Recruitment Source"), mea("Employees Ever"), mea("Turnover")],
        {"RecruitmentSource": "Source", "Employees Ever": "Hires"},
        {"Recruitment Source.RecruitmentSource": 180, "Employees.Employees Ever": 96, "Employees.Turnover": 96}, "Color Turnover",
        sort=(mea("Employees Ever"), "Descending"))

# ================================================================ page 2: people
P = Page(PAGES[1]); P.chrome(); P.tiles(["KPI Active", "KPI Women", "KPI Avg Tenure", "KPI Avg Age"])
P.bars("gender_dept", "r2a", col("Department", "Department"), "Active Employees", GREEN, "hundredPercentStackedBarChart",
       series=col("Sex"), legend=False, cat_kw={"maxMarginFactor": L("35L"), "innerPadding": L("20L")}, top=58)   # legend drawn in the background
P.bars("age_groups", "r2b", col("AgeGroup"), "Active Employees", BLUE, "clusteredColumnChart", sort=(col("AgeGroup"), "Ascending"))
P.bars("tenure_groups", "r2c", col("TenureGroup"), "Active Employees", GREEN, "clusteredColumnChart", sort=(col("TenureGroup"), "Ascending"))
P.table("positions_table", "r3a", [col("Position", "Position"), mea("Active Employees"), mea("Women Share"), mea("Median Salary"), mea("Avg Tenure Active")],
        {"Active Employees": "Employees", "Women Share": "Women", "Median Salary": "Median salary", "Avg Tenure Active": "Avg tenure (yrs)"},
        {"Position.Position": 220, "Employees.Active Employees": 90, "Employees.Women Share": 90, "Employees.Median Salary": 110, "Employees.Avg Tenure Active": 110},
        sort=(mea("Active Employees"), "Descending"))
P.bars("race_bars", "r3b", col("Race"), "Active Employees", BLUE, sort=(mea("Active Employees"), "Descending"), cat_kw={"maxMarginFactor": L("45L")})

# ================================================================ page 3: talent flow
P = Page(PAGES[2]); P.chrome(); P.tiles(["KPI Hires Total", "KPI Exits Total", "KPI Peak Hire Year", "KPI Hires Since 2016"])
x, y, wd, ht = P.box("r2a")
P.visual("flow_combo", "lineClusteredColumnComboChart", x, y, wd, ht,
         {"Category": [col("Year", "Month")], "Y": [mea("Hires Period"), mea("Exits Period")], "Y2": [mea("Headcount Period End")]},
         names={"Hires Period": "Hires", "Exits Period": "Exits", "Headcount Period End": "Headcount (year end)"},
         objects={"dataPoint": [{"properties": {"fill": color(GREEN)}, "selector": {"metadata": "Employees.Hires Period"}},
                                {"properties": {"fill": color(CORAL)}, "selector": {"metadata": "Employees.Exits Period"}},
                                {"properties": {"fill": color(BLUE)}, "selector": {"metadata": "Employees.Headcount Period End"}}],
                  "legend": LEGEND, "labels": off(),
                  "categoryAxis": CAT(axisType=L("'Categorical'")),
                  "valueAxis": [{"properties": {"show": L("true"), "showAxisTitle": L("false"), "gridlineShow": L("true"), "gridlineColor": color(LINE),
                                                "labelColor": color(MUTED), "fontSize": L("8D"), "start": L("0D"),
                                                "secShow": L("true"), "secShowAxisTitle": L("false"), "secLabelColor": color(MUTED), "secFontSize": L("8D"), "secStart": L("0D")}}],
                  "lineStyles": [{"properties": {"strokeWidth": L("2L"), "showMarker": L("true"), "markerSize": L("4L")}}]},
         sort=(col("Year", "Month"), "Ascending"))
P.bars("source_types", "r2b", col("SourceType", "Recruitment Source"), "Employees Ever", BLUE, sort=(mea("Employees Ever"), "Descending"),
       cat_kw={"maxMarginFactor": L("50L")})
P.bars("hires_dept", "r2c", col("Department", "Department"), "Employees Ever", GREEN, sort=(mea("Employees Ever"), "Descending"), cat_kw={"maxMarginFactor": L("45L")})
P.table("source_quality", "r3a", [col("RecruitmentSource", "Recruitment Source"), col("SourceType", "Recruitment Source"), mea("Employees Ever"),
                                  mea("Leavers"), mea("Turnover"), mea("Exceeds Share")],
        {"RecruitmentSource": "Source", "SourceType": "Channel", "Employees Ever": "Hires", "Exceeds Share": "Rated Exceeds"},
        {"Recruitment Source.RecruitmentSource": 160, "Recruitment Source.SourceType": 140, "Employees.Employees Ever": 80, "Employees.Leavers": 80,
         "Employees.Turnover": 80, "Employees.Exceeds Share": 100}, "Color Turnover", sort=(mea("Employees Ever"), "Descending"))
P.bars("stay_groups", "r3b", col("TenureGroup"), "Leavers", CORAL, "clusteredColumnChart", sort=(col("TenureGroup"), "Ascending"))

# ================================================================ page 4: retention
P = Page(PAGES[3]); P.chrome(); P.tiles(["KPI Turnover All", "KPI Left By Choice", "KPI Let Go", "KPI Median Stay"])
P.bars("turnover_dept", "r2a", col("Department", "Department"), "Turnover", "=Color Turnover Dept", sort=(mea("Turnover"), "Descending"),
       cat_kw={"maxMarginFactor": L("35L")})
P.bars("reason_groups", "r2b", col("TermReasonGroup"), "Leavers", CORAL, sort=(mea("Leavers"), "Descending"), cat_kw={"maxMarginFactor": L("50L")})
P.bars("turnover_engagement", "r2c", col("EngagementBand"), "Turnover", CORAL_LT, "clusteredColumnChart", sort=(col("EngagementBand"), "Ascending"))
P.table("managers_table", "r3a", [col("ManagerName", "Manager"), mea("Employees Ever"), mea("Leavers"), mea("Turnover")],
        {"ManagerName": "Manager", "Employees Ever": "Team size", "Leavers": "Left"},
        {"Manager.ManagerName": 240, "Employees.Employees Ever": 120, "Employees.Leavers": 120, "Employees.Turnover": 120}, "Color Turnover Dept Text",
        sort=(mea("Turnover"), "Descending"))
P.bars("turnover_hire_year", "r3b", col("HireYear"), "Turnover", "=Color Turnover Dept", "clusteredColumnChart", sort=(col("HireYear"), "Ascending"),
       cat_kw={"axisType": L("'Categorical'")})

# ================================================================ page 5: pay & performance
P = Page(PAGES[4]); P.chrome(); P.tiles(["KPI Median Salary", "KPI Women Pay", "KPI Meet Or Exceed", "KPI Engagement"])
P.bars("salary_dept", "r2a", col("Department", "Department"), "Median Salary Chart", GREEN, series=col("Sex"), legend=True,
       sort=(mea("Median Salary Chart"), "Descending"), cat_kw={"maxMarginFactor": L("35L")}, fmt=True)
P.bars("perf_dist", "r2b", col("PerformanceScore"), "Active Employees", BLUE, "clusteredColumnChart", sort=(col("PerformanceScore"), "Ascending"))
P.bars("salary_bands", "r2c", col("SalaryBand"), "Active Employees", GREEN, "clusteredColumnChart", sort=(col("SalaryBand"), "Ascending"))
P.table("perf_table", "r3a", [col("PerformanceScore"), mea("Employees Ever"), mea("Engagement All"), mea("Satisfaction All"), mea("Absences All"), mea("Turnover")],
        {"PerformanceScore": "Performance", "Employees Ever": "Employees", "Engagement All": "Engagement", "Satisfaction All": "Satisfaction", "Absences All": "Absence days"},
        {"Employees.PerformanceScore": 170, "Employees.Employees Ever": 90, "Employees.Engagement All": 100, "Employees.Satisfaction All": 100,
         "Employees.Absences All": 100, "Employees.Turnover": 90}, "Color Turnover Dept Text", sort=(col("PerformanceScore"), "Ascending"))
P.table("late_table", "r3b", [col("Late Status"), mea("Employees Ever"), mea("Perf Score Avg"), mea("Engagement All"), mea("Turnover")],
        {"Late Status": "Status", "Employees Ever": "Employees", "Perf Score Avg": "Perf. score (1–4)", "Engagement All": "Engagement"},
        {"Employees.Late Status": 122, "Employees.Employees Ever": 64, "Employees.Perf Score Avg": 86, "Employees.Engagement All": 70, "Employees.Turnover": 58},
        "Color Turnover Dept Text")
print("PBIP written to", OUT)
