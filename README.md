<img src="brand/header.webp" width="100%" alt="HR workforce analytics: hiring source predicts who stays. 61% of Google Search hires left, against 16% of referrals.">

# Project 03 — HR Workforce Analytics

<a href="https://app.powerbi.com/view?r=eyJrIjoiYjYyYTExODItMTBiNS00NGYzLWIwYWMtZDYzN2M5NWFhMWY5IiwidCI6ImJiYjhjYzEzLTBkOTctNDY1Ny04YTk2LTc2Y2Y5MmRkNzUyOSJ9"><img src="brand/button-live-dashboard.png" width="260" alt="Open the live Power BI dashboard"></a>

[![Workforce overview page](design/hr_workforce_overview.png)](https://app.powerbi.com/view?r=eyJrIjoiYjYyYTExODItMTBiNS00NGYzLWIwYWMtZDYzN2M5NWFhMWY5IiwidCI6ImJiYjhjYzEzLTBkOTctNDY1Ny04YTk2LTc2Y2Y5MmRkNzUyOSJ9)

**Business question:** Who joins, how do they perform, are they paid fairly, and why do they leave?

**Dataset:** [Human Resources Data Set v14](https://www.kaggle.com/datasets/rhuebner/human-resources-data-set) by Dr. Rich Huebner and Dr. Carla Patalano (Kaggle). 311 employees of a fictional company, 36 fields: department, position, manager, recruitment source, hire and termination dates, termination reason, salary, performance score, engagement, satisfaction, absences, lateness and demographics. Licensed for learning and teaching (CC BY-NC-ND 4.0).

**Tools:** Python (pandas) for cleaning, modelling and analysis · dashboard design (SVG) · Power BI (PBIP)

## 1. Cleaning (`scripts/01_clean_hr.py`)
All 311 rows kept. Full log in `data/data_quality_log.md`. Main fixes: trailing spaces in text (433 cells), two-digit birth years (42 rows), department and performance IDs that disagreed with their labels, a missing manager ID for one manager, two managers with two IDs each, and the status ID column that disagreed with the employment status.

## 2. Model (star schema)
- `fact_employee` — one row per employee, with derived tenure, age group, salary band, engagement band and grouped termination reason
- `dim_department`, `dim_position`, `dim_manager`, `dim_recruitment_source`
- `fact_headcount_monthly` — end-of-month headcount, hires and exits (2006 – Feb 2019)

## 3. Headline findings (`scripts/02_analyze_hr.py`, `report/analysis.json`)
- **207 people** at work on 28 Feb 2019, **16% fewer** than the March 2015 peak of 246.
- **Hiring stopped after 2015** (36 hires in 2015, 14 in 2016, 6 in 2017, 1 in 2018) while 13–23 people left every year.
- **Turnover 33%:** 104 of 311 have left, 88 by choice. Career and pay is the top reason family (40), led by "another position" (20).
- **Recruitment source predicts staying:** 61% of Google Search hires and 55% of Diversity Job Fair hires have left, against 16% of referrals and 14% of website applicants.
- **Lateness flags performance problems:** the 33 people who were late in the last 30 days average a review score of 1.7, against 3.1 for everyone else.
- **Pay is fair within roles:** in the same job women earn 0.5% more than men on average. The visible department gap is in Sales (women −5%, 26 people).
- **Managers matter:** in Production, turnover ranges from 24% to 62% depending on the manager.

## 4. Dashboard design
`design/p03_option_e_hr_platform.png` is the mock-up the report is based on: an HR-platform layout with an icon sidebar, pastel KPI tiles, headcount trend, exits donut, exit reasons, department table and hiring-source bars. The final report uses the palette described below. `design/pbi_bg/` holds the background of each report page.

## 5. Power BI report (design option E, five pages)
`powerbi/HR Workforce Analytics.pbip`. The left sidebar is the page menu: each icon is a page-navigation button and the current page is highlighted.

| Page | What it answers | Visuals |
|---|---|---|
| Overview | How is the workforce doing this year? | KPI tiles with year switch (2015–2018) and prior-year comparison, monthly headcount, chose to leave vs let go, top exit reasons, department and hiring-source tables |
| People | Who works here? | Active employees, % women, average tenure and age; gender by department, age groups, tenure groups, positions table, race and ethnicity |
| Talent flow | How do people come in and go out? | Total hires and exits, biggest hiring year, hires since 2016; hires/exits/headcount by year, hires by channel and department, hiring source quality, tenure at exit |
| Retention | Who leaves, and why? | Turnover, left by choice, let go, median stay; turnover by department, engagement band and hiring year, exit reason families, managers table |
| Pay & performance | Is pay fair, and how does performance relate to wellbeing? | Median salary, women's median pay vs men's, % meeting or exceeding, engagement; salary by department and gender, ratings, salary bands, performance and lateness tables |

- **Model (star schema):** `Employees` fact → `Department`, `Position`, `Manager`, `Recruitment Source` (many-to-one). `Month` (Jan 2006–Feb 2019, calculated) and `Year` (2015–2018) are disconnected helper tables. Hidden sort columns keep age, tenure, salary, engagement and performance bands in their natural order; `Late Status` flags anyone late in the last 30 days.
- **Key measures:** `Headcount Month`, `Headcount End Of Year`, `Hires In Year`, `Exits In Year`, `Turnover Rate Year` (exits ÷ average monthly headcount) with prior-year twins; `Hires Period` / `Exits Period` for the yearly flow chart; `Turnover` (share of all hires who left), `Median Stay Leavers`, `Women Pay Ratio`, `Meet Or Exceed Share`, `Exceeds Share`.
- **Interactions:** the Department dropdown is synced across all five pages; the year pills on the Overview drive its KPI tiles.
- **Colours:** Color Hunt palette [#194350 · #FF8882 · #FFC2B4 · #9DBEB8](https://colorhunt.co/palette/194350ff8882ffc2b49dbeb8): deep teal is the main colour (headcount, healthy values, women in gender charts), sage the second series (men, secondary bars), coral only for exits and turnover warnings, peach its soft partner ("let go", smaller exit bars). Slightly deeper shades are used for small text so it stays readable (sage #5E8F88, coral #D45F59, peach #B9694F); greys are tinted toward teal. KPI tiles are coral/peach only when the number is about people leaving.
- **Notes:** the salary-by-department chart leaves out the Executive Office (one person, $250K) so the other departments stay readable.
- **Build:** `scripts/p03_pages.py` (shared layout), `scripts/build_bg_pbi_p03.py` (one static background per page), `scripts/build_pbip_p03.py` (TMDL + PBIR). Data loads from `data/clean/*.csv` (see below).

## 6. Getting the data
The data set's licence (CC BY-NC-ND 4.0) does not allow sharing modified copies, so the raw and cleaned tables are **not included** here. To rebuild them:

1. Download `HRDataset_v14.csv` from [Kaggle](https://www.kaggle.com/datasets/rhuebner/human-resources-data-set) into `data/raw/`.
2. Run `python scripts/01_clean_hr.py data/raw/HRDataset_v14.csv data/clean`
3. Run `python scripts/02_analyze_hr.py data/clean report/analysis.json`
4. Open `powerbi/HR Workforce Analytics.pbip` in Power BI Desktop. The table queries point to a local folder, so change the file paths in Power Query (Transform data → Data source settings) to your `data/clean` folder, then click **Refresh**.

Data credit: Dr. Rich Huebner and Dr. Carla Patalano. The company and its employees are fictional.

## Folder
```
data      data quality log (download the data from Kaggle)
scripts   cleaning, analysis, report and dashboard build scripts
report    manager briefing (Word), analysis.json
design    dashboard mock-up, overview screenshot, page backgrounds
powerbi   Power BI project (PBIP), five pages
```

---

<a href="https://behaajumaa.github.io/"><picture><source media="(prefers-color-scheme: dark)" srcset="brand/mark-dark.svg"><img src="brand/mark-light.svg" width="28" alt="Behaa Jumaa logo"></picture></a>

**Behaa Jumaa**, data analyst. [Portfolio](https://behaajumaa.github.io/) · [LinkedIn](https://www.linkedin.com/in/behaa-jumaa/) · [More projects](https://github.com/Behaajumaa)
