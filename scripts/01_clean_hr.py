"""Project 03 - HR Workforce Analytics: clean the Kaggle HR data set (Huebner & Patalano, v14) and build a star schema.
Usage: python 01_clean_hr.py <raw_csv> <clean_dir>
Outputs: fact_employee.csv, dim_department.csv, dim_position.csv, dim_manager.csv, dim_recruitment_source.csv,
         fact_headcount_monthly.csv, data_quality_log.md"""
import sys
from pathlib import Path
import pandas as pd
import numpy as np

RAW, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
log = []
def note(issue, rows, fix):
    log.append((issue, rows, fix))

d = pd.read_csv(RAW, encoding="utf-8-sig", dtype={"Zip": str})
n0 = len(d)

# ---- 1. text tidy: trailing / double spaces, casing
txt = d.select_dtypes(include=["object", "string"]).columns
before = {c: d[c].copy() for c in txt}
for c in txt:
    d[c] = d[c].astype("string").str.strip().str.replace(r"\s+", " ", regex=True)
changed = int(sum((before[c].fillna("") != d[c].fillna("")).sum() for c in txt))
note("Leading/trailing or repeated spaces in text fields (cells, e.g. 'M ', 'Production       ', 'Data Analyst ')", changed, "Trimmed and collapsed spaces")
n = int(d["HispanicLatino"].isin(["no", "yes"]).sum())
d["HispanicLatino"] = d["HispanicLatino"].str.capitalize()
note("HispanicLatino written as 'no'/'yes' as well as 'No'/'Yes'", n, "Standardised to Yes / No")
d["Sex"] = d["Sex"].map({"F": "Female", "M": "Male"})
d["Employee_Name"] = d["Employee_Name"].str.replace(r"\s*,\s*", ", ", regex=True)

# ---- 2. IDs that disagree with their text label -> rebuild IDs from the label (label is what people read)
dept_ids = {"Admin Offices": 1, "Executive Office": 2, "IT/IS": 3, "Software Engineering": 4, "Production": 5, "Sales": 6}
n = int((d["DeptID"] != d["Department"].map(dept_ids)).sum())
d["DeptID"] = d["Department"].map(dept_ids)
note("DeptID does not match Department (a Software Engineering employee coded as Admin Offices)", n, "DeptID rebuilt from Department name")
perf_ids = {"PIP": 1, "Needs Improvement": 2, "Fully Meets": 3, "Exceeds": 4}
n = int((d["PerfScoreID"] != d["PerformanceScore"].map(perf_ids)).sum())
d["PerfScoreID"] = d["PerformanceScore"].map(perf_ids)
note("PerfScoreID does not match PerformanceScore", n, "PerfScoreID rebuilt from PerformanceScore (1 PIP ... 4 Exceeds)")
status_ok = ((d["EmploymentStatus"] == "Active") & (d["Termd"] == 0)) | ((d["EmploymentStatus"] != "Active") & (d["Termd"] == 1))
n = int(((d["EmpStatusID"] == 1) & (d["EmploymentStatus"] != "Active")).sum() + d["EmpStatusID"].isin([2, 3]).sum())
note("EmpStatusID disagrees with EmploymentStatus (actives coded 2/3, two for-cause leavers coded 1); Termd and EmploymentStatus agree on all rows"
     if status_ok.all() else "EmpStatusID / Termd inconsistent", n, "EmploymentStatus + Termd used; EmpStatusID dropped")

# ---- 3. manager key: one ID per manager name
n = int(d["ManagerID"].isna().sum())
mgr_names = sorted(d["ManagerName"].unique())
mgr_key = {m: i + 1 for i, m in enumerate(mgr_names)}
multi = d.groupby("ManagerName")["ManagerID"].nunique()
note("ManagerID missing (all Webster Butler)", n, "Manager key rebuilt from ManagerName")
note("Same manager with two IDs (Michael Albert 22/30, Brandon R. LeBlanc 1/3)", int(multi[multi > 1].count()), "One key per manager name")
d["ManagerKey"] = d["ManagerName"].map(mgr_key)

# ---- 4. dates
def to_date(s):
    return pd.to_datetime(s, format="%m/%d/%Y", errors="coerce")
d["DateofHire"] = to_date(d["DateofHire"])
d["DateofTermination"] = to_date(d["DateofTermination"])
d["LastPerformanceReview_Date"] = to_date(d["LastPerformanceReview_Date"])
dob = pd.to_datetime(d["DOB"], format="%m/%d/%y", errors="coerce")
n = int((dob.dt.year > 2005).sum())
dob = dob.where(dob.dt.year <= 2005, dob - pd.DateOffset(years=100))
d["DOB"] = dob
note("DOB stored with a two-digit year, so 1950s-60s births parse as 2050s-60s", n, "Moved back 100 years when the year is after 2005")
asof = max(d["DateofHire"].max(), d["DateofTermination"].max(), d["LastPerformanceReview_Date"].max())
note(f"No snapshot date in the file", 0, f"Snapshot date set to the latest date in the data: {asof:%d %b %Y}")
bad = d["DateofTermination"].notna() & (d["DateofTermination"] < d["DateofHire"])
note("Termination before hire", int(bad.sum()), "None found")
miss_term = (d["Termd"] == 1) & d["DateofTermination"].isna()
note("Terminated without a termination date", int(miss_term.sum()), "None found")

# ---- 5. derived fields
end = d["DateofTermination"].fillna(asof)
d["TenureYears"] = ((end - d["DateofHire"]).dt.days / 365.25).round(2)
d["AgeAtSnapshot"] = ((asof - d["DOB"]).dt.days / 365.25).astype(int)
d["AgeGroup"] = pd.cut(d["AgeAtSnapshot"], [0, 29, 39, 49, 59, 120], labels=["Under 30", "30-39", "40-49", "50-59", "60+"]).astype(str)
d["TenureGroup"] = pd.cut(d["TenureYears"], [-0.01, 1, 3, 5, 8, 100], labels=["<1 yr", "1-3 yrs", "3-5 yrs", "5-8 yrs", "8+ yrs"]).astype(str)
d["Status"] = d["EmploymentStatus"].map({"Active": "Active", "Voluntarily Terminated": "Left - voluntary", "Terminated for Cause": "Left - for cause"})
d["Left"] = d["Termd"]
d["LeftVoluntarily"] = (d["EmploymentStatus"] == "Voluntarily Terminated").astype(int)
reason_group = {
    "Another position": "Career & pay", "more money": "Career & pay", "career change": "Career & pay",
    "unhappy": "Work experience", "hours": "Work experience",
    "return to school": "Life event", "relocation out of area": "Life event", "retiring": "Life event", "military": "Life event",
    "maternity leave - did not return": "Life event", "medical issues": "Life event",
    "attendance": "Performance & conduct", "performance": "Performance & conduct", "no-call, no-show": "Performance & conduct",
    "gross misconduct": "Performance & conduct", "Learned that he is a gangster": "Performance & conduct", "Fatal attraction": "Performance & conduct",
}
odd = int(d["TermReason"].isin(["Learned that he is a gangster", "Fatal attraction"]).sum())
d["TermReasonClean"] = d["TermReason"].replace({"N/A-StillEmployed": "Still employed", "Learned that he is a gangster": "misconduct (other)",
                                                "Fatal attraction": "misconduct (other)", "no-call, no-show": "no-call no-show"})
d["TermReasonClean"] = d["TermReasonClean"].where(d["TermReasonClean"] == "Still employed", d["TermReasonClean"].str[:1].str.upper() + d["TermReasonClean"].str[1:])
d["TermReasonGroup"] = d["TermReason"].map(reason_group).fillna("Still employed")
note("Two joke-style termination reasons ('Learned that he is a gangster', 'Fatal attraction')", odd, "Relabelled 'Misconduct (other)'; reasons grouped into 4 families")
d["Position"] = d["Position"].replace({"Data Analyst ": "Data Analyst"})
d["RecruitmentSource"] = d["RecruitmentSource"].replace({"On-line Web application": "Website"})
note("'On-line Web application' (1 row) is the same channel as 'Website'", 1, "Merged into Website")
d["HireYear"] = d["DateofHire"].dt.year
d["SalaryBand"] = pd.cut(d["Salary"], [0, 55000, 65000, 80000, 100000, 1e9], labels=["<55K", "55-65K", "65-80K", "80-100K", "100K+"]).astype(str)
d["EngagementBand"] = pd.cut(d["EngagementSurvey"], [0, 3, 4, 4.5, 5.01], labels=["Low (<3)", "Fair (3-4)", "Good (4-4.5)", "High (4.5+)"], right=False).astype(str)

# ---- 6. star schema
dim_dept = pd.DataFrame({"DeptID": list(dept_ids.values()), "Department": list(dept_ids.keys())})
pos = d.groupby("Position", as_index=False).agg(Department=("Department", "first")).sort_values(["Department", "Position"])
pos.insert(0, "PositionKey", range(1, len(pos) + 1))
d = d.merge(pos[["PositionKey", "Position"]], on="Position", how="left")
dim_mgr = pd.DataFrame({"ManagerKey": list(mgr_key.values()), "ManagerName": list(mgr_key.keys())})
src = sorted(d["RecruitmentSource"].unique())
dim_src = pd.DataFrame({"SourceKey": range(1, len(src) + 1), "RecruitmentSource": src})
dim_src["SourceType"] = dim_src["RecruitmentSource"].map({"Indeed": "Job board", "CareerBuilder": "Job board", "LinkedIn": "Social / network",
    "Employee Referral": "Social / network", "Google Search": "Search & website", "Website": "Search & website",
    "Diversity Job Fair": "Event", "Other": "Other"})
d = d.merge(dim_src[["SourceKey", "RecruitmentSource"]], on="RecruitmentSource", how="left")

fact = d[["EmpID", "Employee_Name", "DeptID", "PositionKey", "ManagerKey", "SourceKey", "Sex", "AgeAtSnapshot", "AgeGroup", "RaceDesc",
          "HispanicLatino", "MaritalDesc", "CitizenDesc", "State", "DateofHire", "DateofTermination", "HireYear", "TenureYears", "TenureGroup",
          "Status", "Left", "LeftVoluntarily", "TermReasonClean", "TermReasonGroup", "Salary", "SalaryBand", "PerformanceScore", "PerfScoreID",
          "EngagementSurvey", "EngagementBand", "EmpSatisfaction", "SpecialProjectsCount", "LastPerformanceReview_Date", "DaysLateLast30",
          "Absences", "FromDiversityJobFairID"]].rename(columns={"Employee_Name": "EmployeeName", "RaceDesc": "Race", "MaritalDesc": "MaritalStatus",
          "CitizenDesc": "Citizenship", "TermReasonClean": "TermReason", "FromDiversityJobFairID": "FromDiversityJobFair",
          "LastPerformanceReview_Date": "LastReviewDate", "EngagementSurvey": "Engagement"})
for c in ["DateofHire", "DateofTermination", "LastReviewDate"]:
    fact[c] = fact[c].dt.strftime("%Y-%m-%d")

# monthly headcount snapshot (end of month), hires and exits per month
months = pd.date_range(d["DateofHire"].min().to_period("M").to_timestamp(), asof, freq="MS")
rows = []
for m in months:
    me = m + pd.offsets.MonthEnd(0)
    active = ((d["DateofHire"] <= me) & (d["DateofTermination"].isna() | (d["DateofTermination"] > me))).sum()
    hires = d["DateofHire"].between(m, me).sum()
    ex = d[d["DateofTermination"].between(m, me)]
    rows.append({"MonthStart": m.strftime("%Y-%m-%d"), "Headcount": int(active), "Hires": int(hires),
                 "ExitsVoluntary": int((ex["LeftVoluntarily"] == 1).sum()), "ExitsForCause": int((ex["LeftVoluntarily"] == 0).sum())})
hc = pd.DataFrame(rows)

fact.to_csv(OUT / "fact_employee.csv", index=False)
dim_dept.to_csv(OUT / "dim_department.csv", index=False)
pos.to_csv(OUT / "dim_position.csv", index=False)
dim_mgr.to_csv(OUT / "dim_manager.csv", index=False)
dim_src.to_csv(OUT / "dim_recruitment_source.csv", index=False)
hc.to_csv(OUT / "fact_headcount_monthly.csv", index=False)

# ---- 7. checks
checks = {
    "One row per employee (EmpID unique)": fact["EmpID"].is_unique,
    "Every employee has a department, position, manager and source key": fact[["DeptID", "PositionKey", "ManagerKey", "SourceKey"]].notna().all().all(),
    "Leavers = rows with a termination date": int(fact["Left"].sum()) == int(fact["DateofTermination"].notna().sum()),
    "Latest headcount = active employees": int(hc["Headcount"].iloc[-1]) == int((fact["Left"] == 0).sum()),
    "Hires in monthly table = employees": int(hc["Hires"].sum()) == len(fact),
    "Exits in monthly table = leavers": int(hc["ExitsVoluntary"].sum() + hc["ExitsForCause"].sum()) == int(fact["Left"].sum()),
}
with open(OUT / "data_quality_log.md", "w", encoding="utf-8") as f:
    f.write(f"# Data quality log - HRDataset_v14\n\nRows in: {n0} · rows out: {len(fact)} (none dropped) · snapshot date: {asof:%Y-%m-%d}\n\n")
    f.write("| Issue | Rows | Fix |\n|---|---:|---|\n")
    for i, r, fx in log:
        f.write(f"| {i} | {r} | {fx} |\n")
    f.write("\n## Checks\n\n")
    for k, v in checks.items():
        f.write(f"- {'PASS' if v else 'FAIL'} - {k}\n")
    f.write("\n## Star schema\n\n- fact_employee (one row per employee) -> dim_department (DeptID), dim_position (PositionKey), dim_manager (ManagerKey), dim_recruitment_source (SourceKey)\n"
            "- fact_headcount_monthly: end-of-month headcount, hires and exits for trend lines\n")
print("snapshot", asof.date(), "| checks:", all(checks.values()))
for k, v in checks.items(): print(("PASS " if v else "FAIL ") + k)
