# Student Performance Data Analysis

**Minor Project | AI/ML with Python Training Program | November 2026 Batch**

## Project overview

This project analyzes student academic performance with Python, Pandas, Matplotlib and Seaborn. It covers data loading, cleaning, exploratory analysis, city-wise comparisons, descriptive statistics, correlations and required visualizations.

**Dataset note:** The names and values in the CSV are synthetic sample data created for this project. They are not actual student records.

**Scope note:** The supplied brief explicitly says that machine-learning model training, performance prediction, web app development and deployment are not required. This repository therefore focuses on data analysis and visualization.

## Problem statement and objectives

Analyze student marks, compare results across cities, and examine associations between study hours, attendance and academic performance.

Objectives:
1. Load and inspect the CSV with Pandas.
2. Identify and handle missing values and duplicate rows.
3. Filter, sort, group and aggregate student records.
4. Calculate subject averages, top performers and city comparisons.
5. Calculate mean, median, mode, range, standard deviation and correlations.
6. Generate all required Matplotlib and Seaborn visualizations.
7. Document at least five findings and the limitations of the analysis.

## Dataset

Source file: `dataset/student_performance.csv`

The CSV contains 8 columns and 31 raw rows (30 distinct student records plus one intentional duplicate). It includes a few intentional missing values to demonstrate cleaning. There is no external dataset URL because the sample records were generated for this project.

| Column | Description |
|---|---|
| Name | Student name (fictional sample) |
| Age | Student age |
| City | City of residence |
| Mathematics | Marks out of 100 |
| Science | Marks out of 100 |
| English | Marks out of 100 |
| Attendance | Attendance percentage |
| Study Hours | Number of study hours |

## Technologies

Python, Pandas, NumPy, Matplotlib, Seaborn, CSV, Jupyter Notebook, Pillow and ReportLab.

## Folder structure

```text
Student-Performance-/
├── dataset/student_performance.csv
├── notebooks/student_performance_analysis.ipynb
├── src/
│   ├── student_performance_analysis.py
│   ├── generate_report.py
│   └── EXECUTION.md
├── visualizations/
│   ├── bar_chart.png
│   ├── line_chart.png
│   ├── pie_chart.png
│   ├── histogram_5_bins.png
│   ├── histogram_10_bins.png
│   ├── histogram_15_bins.png
│   ├── scatter_plot.png
│   ├── box_plot.png
│   ├── count_plot.png
│   └── correlation_heatmap.png
├── reports/project_report.pdf
├── requirements.txt
└── README.md
```

## Cleaning and preprocessing

The analysis removes exact duplicate rows, converts numerical columns, fills missing numerical values with their column medians, and labels an unknown city as `Not Recorded`. In the included CSV, 4 missing cells and 1 duplicate row are handled, leaving 30 records and no remaining missing values.

## Methodology

- Overall Average is the arithmetic mean of Mathematics, Science and English.
- The top five students are sorted by Overall Average in descending order.
- City performance is compared using mean Overall Average.
- The academic-support screening rule is **Overall Average below 50 OR Attendance below 65%**. This is a project-defined screening rule, not an institutional standard.
- Pearson correlation describes linear association, not causation.

## Results and insights

Results from the cleaned synthetic dataset:

- 30 distinct student records remain after cleaning.
- Sara Fernandes has the highest overall average: **91.07/100**.
- Chennai is the highest-performing city by mean overall average: **78.49/100** (5 students).
- Rajkot has the lowest city mean in this sample: **55.56/100** (6 students).
- Science has the highest subject mean: **66.88/100**.
- Eight students (26.7%) meet the project's academic-support screening rule.

### Correlation results

| Variable pair | Pearson r |
|---|---:|
| Study Hours and Overall Average | 0.933 |
| Attendance and Overall Average | 0.921 |
| Study Hours and Attendance | 0.909 |

These positive associations are observed in this synthetic sample only. They do not establish cause and effect and should not be generalized to other student groups.

### Seven meaningful insights

1. Sara Fernandes has the highest overall average (91.07/100).
2. Chennai has the highest city mean (78.49/100); Rajkot has the lowest city mean (55.56/100).
3. Study hours and overall average show a strong positive association (r = 0.933).
4. Attendance and overall average show a strong positive association (r = 0.921).
5. Study hours and attendance show a strong positive association (r = 0.909).
6. Science has the highest subject mean (66.88/100), while Mathematics has the lowest (66.28/100).
7. Eight students (26.7%) meet the stated project screening rule for possible academic support.

## Sample visualizations

The complete set of ten labelled charts is available in the `visualizations/` folder. Selected examples are embedded below.

![City-wise average overall academic performance](visualizations/bar_chart.png)

![Subject-wise mean marks](visualizations/line_chart.png)

![Correlation heatmap for numerical attributes](visualizations/correlation_heatmap.png)

## Installation and execution

Use Python 3.10 or later.

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python src/student_performance_analysis.py
python src/generate_report.py
jupyter notebook notebooks/student_performance_analysis.ipynb
```

The analysis script saves the ten requested charts in `visualizations/`. The report script creates `reports/project_report.pdf`. A GitHub Actions workflow also regenerates these outputs when project source/data files are updated on `main`.

## Limitations

The records are synthetic and the sample size is small. The support threshold is defined for this project and may not match institutional policy. Correlation does not establish causation. No machine-learning training, prediction, web app or deployment is included because the supplied project brief excludes them.
