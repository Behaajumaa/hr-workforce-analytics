"""Project 03 - HR Workforce Analytics: headline numbers for the report and dashboard design.
Usage: python 02_analyze_hr.py <clean_dir> <out_json>"""
import sys, json
from pathlib import Path
import pandas as pd

C = Path(sys.argv[1])
f = (pd.read_csv(C / "fact_employee.csv")
     .merge(pd.read_csv(C / "dim_department.csv"), on="DeptID")
     .merge(pd.read_csv(C / "dim_recruitment_source.csv"), on="SourceKey")
     .merge(pd.read_csv(C / "dim_manager.csv"), on="ManagerKey")
     .merge(pd.read_csv(C / "dim_position.csv")[["PositionKey", "Position"]], on="PositionKey"))
h = pd.read_csv(C / "fact_headcount_monthly.csv")
h["Year"] = h["MonthStart"].str[:4].astype(int)
R = {}
act = f[f["Left"] == 0]
R["kpi"] = {
    "ever_employed": len(f), "active": len(act), "left": int(f["Left"].sum()), "left_vol": int(f["LeftVoluntarily"].sum()),
    "left_cause": int(f["Left"].sum() - f["LeftVoluntarily"].sum()), "turnover": round(f["Left"].mean(), 4),
    "peak_hc": int(h["Headcount"].max()), "peak_month": h.loc[h["Headcount"].idxmax(), "MonthStart"],
    "avg_tenure_active": round(act["TenureYears"].mean(), 1), "median_salary": int(act["Salary"].median()),
    "engagement": round(act["Engagement"].mean(), 2), "absence_days": round(act["Absences"].mean(), 1),
    "female_share": round((act["Sex"] == "Female").mean(), 3),
}
y = h.groupby("Year").agg(headcount=("Headcount", "last"), hires=("Hires", "sum"), vol=("ExitsVoluntary", "sum"), cause=("ExitsForCause", "sum")).reset_index()
R["years"] = y.to_dict("records")
src = f.groupby("RecruitmentSource").agg(hires=("EmpID", "size"), left=("Left", "sum"), exceeds=("PerfScoreID", lambda s: (s == 4).mean())).reset_index()
src["turnover"] = (src["left"] / src["hires"]).round(3)
R["sources"] = src[src["hires"] >= 10].sort_values("turnover").to_dict("records")
perf = f.groupby(["PerfScoreID", "PerformanceScore"]).agg(n=("EmpID", "size"), turnover=("Left", "mean"), engagement=("Engagement", "mean")).reset_index()
R["performance"] = perf.round(3).to_dict("records")
late = f.groupby(f["DaysLateLast30"] > 0).agg(n=("EmpID", "size"), perf=("PerfScoreID", "mean"), eng=("Engagement", "mean"), turnover=("Left", "mean")).round(2)
R["late"] = {"late": late.loc[True].to_dict(), "on_time": late.loc[False].to_dict()}
pay = act.groupby(["Department", "Sex"])["Salary"].median().unstack()
cnt = act.groupby(["Department", "Sex"]).size().unstack()
R["pay_dept"] = [{"dept": d, "female": None if pd.isna(pay.loc[d, "Female"]) else int(pay.loc[d, "Female"]),
                  "male": None if pd.isna(pay.loc[d].get("Male")) else int(pay.loc[d, "Male"]),
                  "nF": int(cnt.loc[d].get("Female", 0) or 0), "nM": int(0 if pd.isna(cnt.loc[d].get("Male")) else cnt.loc[d, "Male"])}
                 for d in pay.index if d != "Executive Office"]
p = f.groupby(["Position", "Sex"])["Salary"].mean().unstack().dropna()
w = f.groupby("Position").size()[p.index]
R["same_role_gap"] = round(float(((p["Female"] / p["Male"] - 1) * w).sum() / w.sum()), 4)
R["reason_groups"] = f[f["Left"] == 1]["TermReasonGroup"].value_counts().to_dict()
R["reasons_top"] = f[f["Left"] == 1]["TermReason"].value_counts().head(6).to_dict()
mg = f[f["Department"] == "Production"].groupby("ManagerName").agg(n=("EmpID", "size"), turnover=("Left", "mean")).reset_index()
R["prod_managers"] = mg.sort_values("turnover", ascending=False).round(3).to_dict("records")
R["dept"] = f.groupby("Department").agg(n=("EmpID", "size"), turnover=("Left", "mean"), absence=("Absences", "mean")).round(3).reset_index().to_dict("records")
R["tenure_leavers_median"] = round(f[f["Left"] == 1]["TenureYears"].median(), 1)
t = pd.crosstab(f["HireYear"], f["Status"])
R["hire_year_status"] = {int(y): {st: int(t.loc[y, st]) for st in t.columns} for y in t.index}
json.dump(R, open(sys.argv[2], "w"), indent=1, default=str)
print(json.dumps(R["kpi"], indent=1)); print("same-role gap", R["same_role_gap"])
