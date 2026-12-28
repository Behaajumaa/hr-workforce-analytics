// Project 03 - manager briefing (Word).  Usage: node build_report_docx.js <chart.png> <out.docx>
const fs = require("fs");
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, ImageRun, AlignmentType, LevelFormat,
        WidthType, BorderStyle, ShadingType, Footer, PageNumber, TabStopType } = require("docx");

const TEAL = "194350", SAGE_TX = "5E8F88", CORAL = "D45F59", INK = "192B32", BODY = "3E4E54", MUTED = "7A8A8E", LINE = "D7E0E0", TINT = "EEF4F3", CORAL_TINT = "FFEFEC";
const FONT = "Arial";
const W = 9746;                       // A4 text width at 0.85" margins (11906 - 2*1080)
const r = (text, o = {}) => new TextRun({ text, font: FONT, size: o.size || 20, bold: o.bold, color: o.color || BODY, italics: false });
const p = (runs, o = {}) => new Paragraph({ children: Array.isArray(runs) ? runs : [r(runs)], spacing: { before: o.before || 0, after: o.after ?? 100, line: 276 }, alignment: o.align, keepNext: o.keepNext, ...(o.numbering ? { numbering: o.numbering } : {}) });
const h1 = (t) => new Paragraph({ children: [r(t, { size: 26, bold: true, color: TEAL })], spacing: { before: 220, after: 80 }, keepNext: true,
                                   border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: LINE, space: 3 } } });
const finding = (title, text) => [
  new Paragraph({ children: [r(title, { bold: true, color: INK, size: 21 })], spacing: { before: 120, after: 30 }, keepNext: true }),
  p(text, { after: 60 }) ];
const bullet = (runs) => p(runs, { numbering: { reference: "dots", level: 0 }, after: 50 });
const num = (runs) => p(runs, { numbering: { reference: "nums", level: 0 }, after: 60 });
const border = { style: BorderStyle.SINGLE, size: 4, color: LINE };
const borders = { top: border, bottom: border, left: border, right: border };

function kpiTable() {
  const rows = [
    ["Active employees", "207", "down from a peak of 246 (Mar 2015), −16%"],
    ["Employees ever hired", "311", "since 2006"],
    ["Have left", "104 (33%)", "88 by choice, 16 let go for cause"],
    ["Turnover rate 2018", "6.1%", "up from 3.6% in 2017"],
    ["New hires 2018", "1", "vs 83 in 2011"],
    ["Median stay of leavers", "3.4 years", "most leave between year 1 and year 5"],
    ["Median salary", "$63,051", "women's median is 98% of men's"],
    ["Engagement", "4.1 / 5", "average, active employees"],
  ];
  const cw = [3000, 1700, 5046];
  const cell = (t, i, head, warn) => new TableCell({
    borders, width: { size: cw[i], type: WidthType.DXA },
    shading: { fill: head ? TEAL : (warn ? CORAL_TINT : (i === 0 ? TINT : "FFFFFF")), type: ShadingType.CLEAR, color: "auto" },
    margins: { top: 60, bottom: 60, left: 110, right: 110 },
    children: [new Paragraph({ children: [r(t, { size: head ? 18 : 19, bold: head || i === 1, color: head ? "FFFFFF" : (i === 1 ? (warn ? CORAL : INK) : BODY) })],
                               alignment: i === 1 ? AlignmentType.RIGHT : AlignmentType.LEFT })] });
  const warnRows = new Set([2, 3, 4]);
  return new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: cw, rows: [
    new TableRow({ tableHeader: true, children: ["Measure", "Value", "Context"].map((t, i) => cell(t, i, true)) }),
    ...rows.map((row, k) => new TableRow({ children: row.map((t, i) => cell(t, i, false, warnRows.has(k))) })) ] });
}

const chart = fs.readFileSync(process.argv[2]);
const children = [
  new Paragraph({ children: [r("HR WORKFORCE ANALYTICS", { size: 17, bold: true, color: SAGE_TX })], spacing: { after: 40 } }),
  new Paragraph({ children: [r("Workforce briefing for managers", { size: 40, bold: true, color: TEAL })], spacing: { after: 60 } }),
  p([r("Snapshot 28 February 2019 · 311 employee records · Prepared by Behaa Jumaa", { size: 18, color: MUTED })], { after: 160 }),

  // summary box
  new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: [W], rows: [new TableRow({ children: [new TableCell({
    width: { size: W, type: WidthType.DXA }, shading: { fill: TINT, type: ShadingType.CLEAR, color: "auto" },
    borders: { top: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" }, bottom: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" },
               right: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" }, left: { style: BorderStyle.SINGLE, size: 24, color: TEAL } },
    margins: { top: 140, bottom: 140, left: 220, right: 220 },
    children: [
      p([r("In short", { bold: true, color: TEAL, size: 21 })], { after: 60 }),
      p([r("The workforce is shrinking because hiring has almost stopped while people keep leaving. Headcount is down 16% from its 2015 peak, and in 2018 the company hired 1 person and lost 13. "),
         r("Most of the loss is in Production", { bold: true, color: INK }),
         r(", where 40% of everyone hired has left and three teams have lost more than half of their people. Pay is broadly fair, and the main reasons people give for leaving are career and pay.")], { after: 60 }),
      p([r("Priority: ", { bold: true, color: CORAL }), r("restart planned hiring for Production, review the three high-turnover teams, and move recruiting spend to the channels whose hires stay.")], { after: 0 }),
    ] })] })] }),

  h1("Key numbers"),
  kpiTable(),

  h1("What the data shows"),
  ...finding("1. Hiring has almost stopped, and exits now outnumber hires",
    "Hiring fell from 83 people in 2011 to 1 in 2018. Since 2016 more people have left than joined every year, so headcount has slipped from 229 at the end of 2015 to 207 today. The 2018 turnover rate (6.1%) is the highest since 2016."),
  new Paragraph({ children: [new ImageRun({ type: "png", data: chart, transformation: { width: 610, height: 231 },
    altText: { title: "Hires and exits per year", description: "Hires per year fell from 83 in 2011 to 1 in 2018; exits exceeded hires from 2016.", name: "hires_exits" } })],
    alignment: AlignmentType.CENTER, spacing: { before: 60, after: 20 } }),
  p([r("Hires and exits per year, 2010–2018", { size: 16, color: MUTED })], { align: AlignmentType.CENTER, after: 80 }),
  ...finding("2. Production is where people are lost",
    "Production holds 61% of active staff, and 40% of its 209 hires have left, compared with 16–22% in Sales, IT/IS and Admin. Within Production the manager makes a clear difference: Amy Dunn and Webster Butler have each lost 62% of their teams and Kissy Sullivan 55%, while Ketsia Liebig, with a similar team size, has lost 24%."),
  ...finding("3. The hiring channel predicts who stays",
    "Employee referrals (16% have left) and the company website (14%) bring people who stay. Google Search (61%), Diversity Job Fair (55%) and CareerBuilder (48%) do not. Job-fair hires are, however, the most likely to be rated Exceeds (21%), so the fix for that channel is better onboarding rather than dropping it."),
  ...finding("4. People leave for career and pay",
    "Career and pay explain 40 of the 104 exits; the most common single reasons are another position (20), being unhappy (14) and more money (11). Leavers stayed a median of 3.4 years, and 70 of them left between their first and fifth year, which points to a gap in career progression around years 2–4."),
  ...finding("5. Lateness is an early warning sign; the engagement survey alone is not",
    "The 33 employees who were late in the last 30 days score far lower on performance (1.7 vs 3.1 out of 4) and engagement (2.7 vs 4.3), and 48% of this group has left, against 32% of others. By contrast, highly engaged employees left at almost the same rate (36%) as the least engaged, so the survey score should not be the only warning signal."),
  ...finding("6. Pay is broadly fair, with one exception",
    "In the same job, women earn on average 0.5% more than men, and the overall median for women is 98% of the median for men. Sales is the exception: the median for women there is about 5% lower ($62.4K vs $66.1K across 26 people), which is worth checking role by role."),

  h1("Recommendations"),
  num([r("Restart planned hiring for Production. ", { bold: true, color: INK }), r("Hire at least enough to replace yearly exits (13 in 2018), using referrals and the company website first.")]),
  num([r("Review the three high-turnover Production teams. ", { bold: true, color: INK }), r("Hold exit and stay interviews, and pair those managers with peers whose teams stay, such as Ketsia Liebig.")]),
  num([r("Move recruiting spend to channels whose hires stay. ", { bold: true, color: INK }), r("Grow the referral programme; keep the diversity job fair but add a structured first-year onboarding plan; reduce Google Search and CareerBuilder.")]),
  num([r("Add a career and pay conversation at the two-year mark. ", { bold: true, color: INK }), r("Most people who leave do so in years 1–5 for career or pay reasons.")]),
  num([r("Use lateness as a monthly early-warning flag. ", { bold: true, color: INK }), r("Managers should follow up quickly with anyone late more than once in a month.")]),
  num([r("Check Sales pay by role. ", { bold: true, color: INK }), r("Confirm the 5% gap in median pay for women is explained by job level and not by gender.")]),

  h1("About the data"),
  p([r("Source: Human Resources Data Set v14 by Dr. Rich Huebner and Dr. Carla Patalano (Kaggle), a realistic teaching dataset rather than records of a real company. 311 employees hired 2006–2018, snapshot 28 February 2019. Turnover means the share of everyone ever hired who has left; the yearly turnover rate is exits in the year divided by average monthly headcount. Full detail is in the five-page Power BI dashboard (Overview, People, Talent flow, Retention, Pay & performance).", { size: 17, color: MUTED })], { after: 0 }),
];

const doc = new Document({
  creator: "Behaa Jumaa", title: "HR workforce briefing for managers",
  styles: { default: { document: { run: { font: FONT, size: 20 } } } },
  numbering: { config: [
    { reference: "dots", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 260 } } } }] },
    { reference: "nums", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 300 } }, run: { bold: true, color: TEAL } } }] } ] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1000, bottom: 1000, left: 1080, right: 1080 } } },
    footers: { default: new Footer({ children: [new Paragraph({ tabStops: [{ type: TabStopType.RIGHT, position: W }],
      children: [r("HR workforce briefing · February 2019", { size: 16, color: MUTED }), new TextRun({ text: "\tPage ", font: FONT, size: 16, color: MUTED }),
                 new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 16, color: MUTED })] })] }) },
    children }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(process.argv[3], b); console.log("written", process.argv[3]); });
