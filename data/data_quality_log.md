# Data quality log - HRDataset_v14

Rows in: 311 · rows out: 311 (none dropped) · snapshot date: 2019-02-28

| Issue | Rows | Fix |
|---|---:|---|
| Leading/trailing or repeated spaces in text fields (cells, e.g. 'M ', 'Production       ', 'Data Analyst ') | 433 | Trimmed and collapsed spaces |
| HispanicLatino written as 'no'/'yes' as well as 'No'/'Yes' | 2 | Standardised to Yes / No |
| DeptID does not match Department (a Software Engineering employee coded as Admin Offices) | 2 | DeptID rebuilt from Department name |
| PerfScoreID does not match PerformanceScore | 2 | PerfScoreID rebuilt from PerformanceScore (1 PIP ... 4 Exceeds) |
| EmpStatusID disagrees with EmploymentStatus (actives coded 2/3, two for-cause leavers coded 1); Termd and EmploymentStatus agree on all rows | 27 | EmploymentStatus + Termd used; EmpStatusID dropped |
| ManagerID missing (all Webster Butler) | 8 | Manager key rebuilt from ManagerName |
| Same manager with two IDs (Michael Albert 22/30, Brandon R. LeBlanc 1/3) | 2 | One key per manager name |
| DOB stored with a two-digit year, so 1950s-60s births parse as 2050s-60s | 42 | Moved back 100 years when the year is after 2005 |
| No snapshot date in the file | 0 | Snapshot date set to the latest date in the data: 28 Feb 2019 |
| Termination before hire | 0 | None found |
| Terminated without a termination date | 0 | None found |
| Two joke-style termination reasons ('Learned that he is a gangster', 'Fatal attraction') | 2 | Relabelled 'Misconduct (other)'; reasons grouped into 4 families |
| 'On-line Web application' (1 row) is the same channel as 'Website' | 1 | Merged into Website |

## Checks

- PASS - One row per employee (EmpID unique)
- PASS - Every employee has a department, position, manager and source key
- PASS - Leavers = rows with a termination date
- PASS - Latest headcount = active employees
- PASS - Hires in monthly table = employees
- PASS - Exits in monthly table = leavers

## Star schema

- fact_employee (one row per employee) -> dim_department (DeptID), dim_position (PositionKey), dim_manager (ManagerKey), dim_recruitment_source (SourceKey)
- fact_headcount_monthly: end-of-month headcount, hires and exits for trend lines
