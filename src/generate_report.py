"""Create the PDF project report from the cleaned dataset and generated charts."""
from __future__ import annotations

import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image as ReportImage
)

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from student_performance_analysis import run_analysis  # noqa: E402

OUTPUT = ROOT / "reports" / "project_report.pdf"


def build_report() -> Path:
    results = run_analysis(ROOT, print_summary=False)
    data = results["analysis_data"]
    cleaning = results["cleaning_summary"]
    stats = results["statistics"]
    cities = results["city_summary"]
    top_five = results["top_five"]
    support = results["support_students"]
    corr = results["correlations"]
    insights = results["insights"]

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(OUTPUT), pagesize=A4, rightMargin=17*mm, leftMargin=17*mm,
        topMargin=16*mm, bottomMargin=17*mm,
        title="Student Performance Data Analysis",
        author="AI/ML with Python Training Program - November 2026 Batch"
    )
    base = getSampleStyleSheet()
    title = ParagraphStyle("ProjectTitle", parent=base["Title"], fontSize=22, leading=27,
                           textColor=colors.HexColor("#17365D"), alignment=TA_CENTER)
    h1 = ParagraphStyle("Section", parent=base["Heading1"], fontSize=15, leading=19,
                        textColor=colors.HexColor("#17365D"), spaceBefore=5, spaceAfter=7)
    h2 = ParagraphStyle("SubSection", parent=base["Heading2"], fontSize=10.5, leading=13,
                        textColor=colors.HexColor("#24476B"), spaceBefore=5, spaceAfter=4)
    body = ParagraphStyle("BodySmall", parent=base["BodyText"], fontSize=8.8, leading=12, spaceAfter=5)
    small = ParagraphStyle("Small", parent=body, fontSize=7.4, leading=9.5)
    center = ParagraphStyle("Center", parent=body, alignment=TA_CENTER)

    def p(text: str, style=body):
        return Paragraph(text, style)

    def table(rows, widths, font=7.5):
        t = Table(rows, colWidths=widths, repeatRows=1, hAlign="LEFT")
        t.setStyle(TableStyle([
            ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
            ("FONTNAME", (0,1), (-1,-1), "Helvetica"),
            ("FONTSIZE", (0,0), (-1,-1), font),
            ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#AAB4C0")),
            ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#DCE6F1")),
            ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
            ("LEFTPADDING", (0,0), (-1,-1), 4),
            ("RIGHTPADDING", (0,0), (-1,-1), 4),
            ("TOPPADDING", (0,0), (-1,-1), 4),
            ("BOTTOMPADDING", (0,0), (-1,-1), 4),
        ]))
        return t

    def add_chart(story, filename, caption, width=170*mm, max_height=93*mm):
        path = ROOT / "visualizations" / filename
        if not path.exists():
            raise FileNotFoundError(f"Missing chart: {path}. Run the analysis script first.")
        image = ReportImage(str(path))
        ratio = image.imageHeight / image.imageWidth
        image.drawWidth = width
        image.drawHeight = width * ratio
        if image.drawHeight > max_height:
            image.drawHeight = max_height
            image.drawWidth = max_height / ratio
        story.extend([image, p(caption, center), Spacer(1, 2*mm)])

    story = [
        Spacer(1, 23*mm),
        p("STUDENT PERFORMANCE<br/>DATA ANALYSIS", title),
        Spacer(1, 3*mm),
        p("Minor Project Report | AI/ML with Python Training Program | November 2026 Batch", center),
        Spacer(1, 8*mm),
        table([
            ["Project detail", "Description"],
            ["Project type", "Minor Project"],
            ["Clean dataset", f"{len(data)} student records"],
            ["Raw CSV", f"{cleaning['raw_rows']} rows and {cleaning['raw_columns']} columns"],
            ["Technologies", "Python, Pandas, Matplotlib, Seaborn, CSV and Jupyter Notebook"],
            ["Focus", "Data cleaning, descriptive analysis, statistics and visualizations"],
        ], [43*mm, 125*mm], 8),
        Spacer(1, 8*mm),
        p("<b>Dataset note:</b> Names and values are synthetic sample data created for this project. "
          "They are not actual student records and were not collected from an institution."),
        p("<b>Scope note:</b> The supplied project brief states that machine-learning model training, "
          "performance prediction, web app development and deployment are not required. This report "
          "therefore focuses on data analysis and visualization."),
        PageBreak(),
        p("1. Project Introduction", h1),
        p("Student performance can be examined through subject marks, attendance, study hours, age and city. "
          "This project uses Python libraries to organize a small dataset, check its quality, summarize "
          "academic results, compare city groups and visualize selected relationships."),
        p("2. Problem Statement and Objectives", h1),
        p("<b>Problem statement:</b> Analyze student academic performance using Pandas, Matplotlib and "
          "Seaborn, compare results across cities, and examine relationships between study hours, "
          "attendance and academic marks."),
        table([["No.", "Objective"]] + [[str(i), x] for i, x in enumerate([
            "Load and inspect the CSV dataset.",
            "Identify missing values and duplicate records; prepare clean data.",
            "Filter, sort, group and aggregate the student records.",
            "Calculate subject-wise and overall academic averages.",
            "Perform descriptive statistical and correlation analysis.",
            "Create the required Matplotlib and Seaborn visualizations.",
            "Identify top students, the leading city and records meeting the support screen."
        ], 1)], [13*mm, 155*mm], 7.7),
        p("3. Dataset Description", h1),
        p("The CSV contains Name, Age, City, Mathematics, Science, English, Attendance and Study Hours. "
          "Marks are on a 0-100 scale; attendance is a percentage. The sample records were generated "
          "for this project, so there is no external data source URL."),
        p("4. Data Cleaning and Preprocessing", h1),
        table([
            ["Check", "Result / treatment"],
            ["Raw data", f"{cleaning['raw_rows']} rows x {cleaning['raw_columns']} columns"],
            ["Missing values", f"{cleaning['missing_total_before']} cells identified; numerical missing values filled using column medians"],
            ["Missing city", "Stored as Not Recorded instead of assigning an unknown city"],
            ["Duplicate records", f"{cleaning['duplicates_removed']} exact duplicate row removed"],
            ["Numerical attributes", "Converted to numeric data types; marks and attendance kept within 0-100"],
            ["Clean data", f"{cleaning['clean_rows']} rows; {cleaning['missing_total_after']} missing values remain"],
        ], [37*mm, 131*mm], 7.2),
        PageBreak(),
        p("5. Data Analysis Methodology", h1),
        p("The workflow loads and explores the CSV, inspects dimensions, columns, data types and descriptive "
          "summary, checks missing values and duplicates, cleans the records, performs filtering and sorting, "
          "groups by city, calculates averages and descriptive statistics, generates plots, and examines "
          "correlations. Overall Average is the arithmetic mean of Mathematics, Science and English."),
        p("6. Statistical Analysis", h1),
        table([["Attribute", "Mean", "Median", "Mode", "Range", "Std. dev."]] + [
            [str(r["Attribute"]), f"{r['Mean']:.2f}", f"{r['Median']:.2f}", str(r["Mode"]),
             f"{r['Range']:.2f}", f"{r['Standard Deviation']:.2f}"]
            for _, r in stats.iterrows()
        ], [29*mm, 20*mm, 20*mm, 51*mm, 21*mm, 27*mm], 6.6),
        Spacer(1, 2*mm),
        p("Mode is reported when one or more values repeat; otherwise it is shown as No repeated value.", small),
        p("7. City-wise Performance", h2),
        table([["City", "Students", "Math avg.", "Science avg.", "English avg.", "Overall avg."]] + [
            [str(r["City"]), str(int(r["Student_Count"])), f"{r['Mathematics_Average']:.1f}",
             f"{r['Science_Average']:.1f}", f"{r['English_Average']:.1f}", f"{r['Overall_Average']:.2f}"]
            for _, r in cities.iterrows()
        ], [34*mm, 18*mm, 24*mm, 24*mm, 24*mm, 24*mm], 6.8),
        p("8. Top Five Students", h2),
        table([["Name", "City", "Math", "Science", "English", "Overall"]] + [
            [str(r["Name"]), str(r["City"]), f"{r['Mathematics']:.1f}", f"{r['Science']:.1f}",
             f"{r['English']:.1f}", f"{r['Overall Average']:.2f}"]
            for _, r in top_five.iterrows()
        ], [42*mm, 30*mm, 20*mm, 22*mm, 22*mm, 22*mm], 6.8),
        p("Academic-support screen: Overall Average below 50 OR Attendance below 65%. "
          f"This project-defined rule flags {len(support)} of {len(data)} records; it is not a diagnosis "
          "or formal institutional standard.", small),
        PageBreak(),
        p("Students Identified for Possible Academic Support", h1),
        p("The following records meet the project-defined screening rule. This list is intended to guide "
          "review of the sample data and should not be treated as a formal academic assessment.", body),
        table([["Student", "City", "Overall Average", "Attendance"]] + [
            [str(r["Name"]), str(r["City"]), f"{r['Overall Average']:.2f}", f"{r['Attendance']:.1f}%"]
            for _, r in support.iterrows()
        ], [54*mm, 42*mm, 36*mm, 36*mm], 7.3),
        PageBreak(),
        p("9. Data Visualizations - Matplotlib", h1),
    ]
    add_chart(story, "bar_chart.png", "Figure 1. Mean overall academic performance by city.")
    add_chart(story, "line_chart.png", "Figure 2. Subject-wise average marks.")
    story.append(PageBreak())
    story.append(p("10. Pie Chart and Histogram", h1))
    add_chart(story, "pie_chart.png", "Figure 3. Student distribution by city.", width=145*mm, max_height=82*mm)
    add_chart(story, "histogram_5_bins.png", "Figure 4. Overall-average distribution using 5 bins.", max_height=76*mm)
    story.append(PageBreak())
    story.append(p("11. Histogram Bin Comparison", h1))
    story.append(p("Five bins give a broad distribution summary, ten bins show more detail, and fifteen bins "
                   "provide finer intervals that may appear more variable with a small dataset."))
    add_chart(story, "histogram_10_bins.png", "Figure 5. Overall-average distribution using 10 bins.", max_height=78*mm)
    add_chart(story, "histogram_15_bins.png", "Figure 6. Overall-average distribution using 15 bins.", max_height=78*mm)
    story.append(PageBreak())
    story.append(p("12. Data Visualizations - Seaborn", h1))
    add_chart(story, "scatter_plot.png", "Figure 7. Study hours versus overall average; city is shown by color and attendance by marker size.")
    add_chart(story, "box_plot.png", "Figure 8. Distribution of marks across the three subjects.")
    story.append(PageBreak())
    story.append(p("13. Data Visualizations - Seaborn (continued)", h1))
    add_chart(story, "count_plot.png", "Figure 9. Number of student records by city.")
    add_chart(story, "correlation_heatmap.png", "Figure 10. Correlation heatmap of numerical attributes.", width=158*mm, max_height=91*mm)
    story.append(PageBreak())
    story.extend([
        p("14. Correlation Analysis", h1),
        table([
            ["Variable pair", "Pearson correlation (r)"],
            ["Study Hours and Overall Average", f"{corr.loc['Study Hours', 'Overall Average']:.3f}"],
            ["Attendance and Overall Average", f"{corr.loc['Attendance', 'Overall Average']:.3f}"],
            ["Study Hours and Attendance", f"{corr.loc['Study Hours', 'Attendance']:.3f}"],
        ], [112*mm, 56*mm], 8),
        p("The observed relationships are positive in this synthetic sample. Pearson correlation describes "
          "linear association only; it does not prove that study hours or attendance caused higher marks. "
          "The values should not be generalized beyond this illustrative dataset."),
        p("15. Meaningful Insights", h1),
    ])
    for i, insight in enumerate(insights, 1):
        story.append(p(f"<b>{i}.</b> {insight}", small))
    best_student = top_five.iloc[0]
    best_city = cities.iloc[0]
    story.extend([
        p("16. Final Findings and Conclusion", h1),
        p(f"The cleaned dataset contains {len(data)} distinct records. {best_student['Name']} has the "
          f"highest overall average ({best_student['Overall Average']:.2f}/100), while {best_city['City']} "
          f"has the highest city mean ({best_city['Overall_Average']:.2f}/100). {len(support)} records meet "
          "the project-defined academic-support screen. The statistics, city aggregates, charts and "
          "correlation table provide a compact descriptive view of the sample."),
        p("The project demonstrates CSV handling, data cleaning, Pandas manipulation, descriptive statistics, "
          "Matplotlib and Seaborn visualizations, and cautious interpretation of correlations. Limitations "
          "include synthetic records, a small sample and a project-defined support threshold. No machine-learning "
          "model or prediction is included because the supplied brief excludes it."),
    ])

    def footer(canvas, document):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#D5DCE5"))
        canvas.line(17*mm, 13*mm, A4[0]-17*mm, 13*mm)
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(colors.HexColor("#5F6B7A"))
        canvas.drawString(17*mm, 8*mm, "Student Performance Data Analysis | November 2026 Batch")
        canvas.drawRightString(A4[0]-17*mm, 8*mm, f"Page {document.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return OUTPUT


if __name__ == "__main__":
    print(f"PDF report created: {build_report()}")
