"""Student Performance Data Analysis - project implementation.

The CSV contains synthetic sample records created solely for this academic project.
The analysis is descriptive; it does not train a machine-learning model or make predictions.
"""
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

SUBJECT_COLUMNS = ["Mathematics", "Science", "English"]
NUMERIC_COLUMNS = ["Age", "Mathematics", "Science", "English", "Attendance", "Study Hours"]
EXPECTED_COLUMNS = ["Name", "Age", "City", "Mathematics", "Science", "English", "Attendance", "Study Hours"]


def load_and_clean_data(csv_path: Path) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Load the raw CSV, report data-quality issues, and return cleaned records."""
    raw_data = pd.read_csv(csv_path)
    original_shape = raw_data.shape
    missing_before = raw_data.isna().sum()
    duplicate_count = int(raw_data.duplicated().sum())
    missing_columns = [column for column in EXPECTED_COLUMNS if column not in raw_data.columns]
    if missing_columns:
        raise ValueError(f"The dataset is missing required columns: {missing_columns}")

    cleaned_data = raw_data.drop_duplicates().copy()
    for column in NUMERIC_COLUMNS:
        cleaned_data[column] = pd.to_numeric(cleaned_data[column], errors="coerce")
    numeric_medians = cleaned_data[NUMERIC_COLUMNS].median()
    cleaned_data[NUMERIC_COLUMNS] = cleaned_data[NUMERIC_COLUMNS].fillna(numeric_medians)
    cleaned_data["City"] = cleaned_data["City"].fillna("Not Recorded")
    if cleaned_data["Name"].isna().any():
        modes = cleaned_data["Name"].mode(dropna=True)
        cleaned_data["Name"] = cleaned_data["Name"].fillna(modes.iloc[0] if not modes.empty else "Unknown Student")

    cleaned_data["Name"] = cleaned_data["Name"].astype(str).str.strip()
    cleaned_data["City"] = cleaned_data["City"].astype(str).str.strip()
    for column in SUBJECT_COLUMNS + ["Attendance"]:
        cleaned_data[column] = cleaned_data[column].clip(lower=0, upper=100)
    cleaned_data["Age"] = cleaned_data["Age"].round().astype(int)
    cleaned_data["Study Hours"] = cleaned_data["Study Hours"].clip(lower=0)
    cleaned_data = cleaned_data.reset_index(drop=True)
    summary = {
        "raw_rows": int(original_shape[0]), "raw_columns": int(original_shape[1]),
        "missing_total_before": int(missing_before.sum()), "duplicates_removed": duplicate_count,
        "clean_rows": int(cleaned_data.shape[0]), "clean_columns": int(cleaned_data.shape[1]),
        "missing_total_after": int(cleaned_data.isna().sum().sum()),
        "numeric_imputation_medians": {str(k): float(v) for k, v in numeric_medians.items()},
    }
    return raw_data, cleaned_data, summary


def add_performance_metrics(cleaned_data: pd.DataFrame) -> pd.DataFrame:
    """Add overall marks and a transparent project-defined support flag."""
    data = cleaned_data.copy()
    data["Overall Average"] = data[SUBJECT_COLUMNS].mean(axis=1).round(2)
    data["Needs Academic Support"] = (data["Overall Average"] < 50) | (data["Attendance"] < 65)
    data["Performance Category"] = pd.cut(
        data["Overall Average"], bins=[-1, 49.999, 74.999, 100],
        labels=["Needs Support", "Satisfactory", "High"]
    ).astype(str)
    return data


def calculate_statistics(data: pd.DataFrame) -> pd.DataFrame:
    """Calculate mean, median, mode, range, and sample standard deviation."""
    rows = []
    for column in NUMERIC_COLUMNS + ["Overall Average"]:
        values = data[column].dropna()
        frequencies = values.value_counts()
        modes = frequencies[frequencies == frequencies.max()].index.tolist() if not frequencies.empty and frequencies.max() > 1 else []
        rows.append({
            "Attribute": column, "Mean": round(float(values.mean()), 2),
            "Median": round(float(values.median()), 2),
            "Mode": ", ".join(f"{float(v):g}" for v in modes) if modes else "No repeated value",
            "Range": round(float(values.max() - values.min()), 2),
            "Standard Deviation": round(float(values.std(ddof=1)), 2),
        })
    return pd.DataFrame(rows)


def city_summary(data: pd.DataFrame) -> pd.DataFrame:
    """Aggregate student count and mean scores by city."""
    return data.groupby("City", as_index=False).agg(
        Student_Count=("Name", "count"),
        Mathematics_Average=("Mathematics", "mean"),
        Science_Average=("Science", "mean"),
        English_Average=("English", "mean"),
        Overall_Average=("Overall Average", "mean"),
        Attendance_Average=("Attendance", "mean"),
    ).sort_values("Overall_Average", ascending=False).round(2).reset_index(drop=True)


def top_students(data: pd.DataFrame, count: int = 5) -> pd.DataFrame:
    """Return students ranked by the arithmetic mean of the three subject marks."""
    return data.sort_values(["Overall Average", "Name"], ascending=[False, True]).head(count)[
        ["Name", "City"] + SUBJECT_COLUMNS + ["Overall Average", "Attendance", "Study Hours"]
    ]


def support_students(data: pd.DataFrame) -> pd.DataFrame:
    """Return records meeting the project's screening criterion."""
    return data.loc[data["Needs Academic Support"]].sort_values(
        ["Overall Average", "Attendance"], ascending=[True, True]
    )[["Name", "City", "Overall Average", "Attendance", "Study Hours"]]


def build_insights(data: pd.DataFrame, cities: pd.DataFrame) -> list[str]:
    """Build findings using values calculated from the cleaned dataset."""
    best = top_students(data, 1).iloc[0]
    best_city, lowest_city = cities.iloc[0], cities.iloc[-1]
    means = data[SUBJECT_COLUMNS].mean().sort_values(ascending=False)
    corr = data[["Study Hours", "Attendance", "Overall Average"]].corr()
    support = support_students(data)
    return [
        f"{best['Name']} from {best['City']} has the highest overall average ({best['Overall Average']:.2f}/100).",
        f"{best_city['City']} has the highest city mean ({best_city['Overall_Average']:.2f}/100); {lowest_city['City']} has the lowest ({lowest_city['Overall_Average']:.2f}/100).",
        f"Study hours and overall average have a positive Pearson association (r = {corr.loc['Study Hours', 'Overall Average']:.3f}).",
        f"Attendance and overall average have a positive Pearson association (r = {corr.loc['Attendance', 'Overall Average']:.3f}).",
        f"Study hours and attendance have a positive Pearson association (r = {corr.loc['Study Hours', 'Attendance']:.3f}).",
        f"{means.index[0]} has the highest subject mean ({means.iloc[0]:.2f}); {means.index[-1]} has the lowest ({means.iloc[-1]:.2f}).",
        f"{len(support)} of {len(data)} students ({len(support)/len(data)*100:.1f}%) meet the project's academic-support screening rule.",
    ]


def generate_visualizations(data: pd.DataFrame, output_dir: Path) -> list[Path]:
    """Create the required Matplotlib and Seaborn charts."""
    output_dir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="notebook")
    created: list[Path] = []

    def save(fig: plt.Figure, filename: str) -> None:
        target = output_dir / filename
        fig.tight_layout()
        fig.savefig(target, dpi=180, bbox_inches="tight")
        plt.close(fig)
        created.append(target)

    city_means = data.groupby("City")["Overall Average"].mean().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    bars = ax.bar(city_means.index, city_means.values)
    ax.set(title="Average Overall Academic Performance by City", xlabel="City", ylabel="Mean overall average (out of 100)", ylim=(0, 100))
    ax.bar_label(bars, fmt="%.1f", padding=3)
    save(fig, "bar_chart.png")

    subject_means = data[SUBJECT_COLUMNS].mean()
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    ax.plot(subject_means.index, subject_means.values, marker="o", linewidth=2)
    ax.set(title="Average Marks Across Subjects", xlabel="Subject", ylabel="Mean marks (out of 100)", ylim=(0, 100))
    ax.grid(True, alpha=0.3)
    save(fig, "line_chart.png")

    counts = data["City"].value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(7.5, 6))
    ax.pie(counts.values, labels=counts.index, autopct="%1.1f%%", startangle=90)
    ax.set_title("Student Distribution by City")
    save(fig, "pie_chart.png")

    for bins in (5, 10, 15):
        fig, ax = plt.subplots(figsize=(8.5, 5.2))
        ax.hist(data["Overall Average"], bins=bins, edgecolor="black", alpha=0.8)
        ax.set(title=f"Distribution of Overall Average ({bins} Histogram Bins)", xlabel="Overall average (out of 100)", ylabel="Number of students")
        save(fig, f"histogram_{bins}_bins.png")

    fig, ax = plt.subplots(figsize=(9, 5.8))
    sns.scatterplot(data=data, x="Study Hours", y="Overall Average", hue="City", size="Attendance", sizes=(35, 230), alpha=0.85, ax=ax)
    ax.set(title="Study Hours vs Overall Academic Average", xlabel="Study hours", ylabel="Overall average (out of 100)")
    save(fig, "scatter_plot.png")

    long_data = data.melt(id_vars=["Name"], value_vars=SUBJECT_COLUMNS, var_name="Subject", value_name="Marks")
    fig, ax = plt.subplots(figsize=(8.5, 5.5))
    sns.boxplot(data=long_data, x="Subject", y="Marks", ax=ax)
    ax.set(title="Distribution of Marks by Subject", xlabel="Subject", ylabel="Marks (out of 100)")
    save(fig, "box_plot.png")

    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    sns.countplot(data=data, x="City", order=sorted(data["City"].unique()), color="#4C72B0", ax=ax)
    ax.set(title="Number of Students by City", xlabel="City", ylabel="Number of students")
    save(fig, "count_plot.png")

    heatmap_columns = NUMERIC_COLUMNS + ["Overall Average"]
    fig, ax = plt.subplots(figsize=(10, 7.5))
    sns.heatmap(data[heatmap_columns].corr(numeric_only=True), annot=True, fmt=".2f", cmap="coolwarm", center=0, linewidths=0.5, square=True, ax=ax)
    ax.set_title("Correlation Heatmap of Numerical Attributes")
    save(fig, "correlation_heatmap.png")
    return created


def run_analysis(project_root: Path, print_summary: bool = True) -> dict[str, Any]:
    project_root = Path(project_root).resolve()
    raw, clean, cleaning = load_and_clean_data(project_root / "dataset" / "student_performance.csv")
    data = add_performance_metrics(clean)
    stats, cities = calculate_statistics(data), city_summary(data)
    top, support = top_students(data), support_students(data)
    correlations = data[["Study Hours", "Attendance", "Overall Average"]].corr().round(3)
    insights = build_insights(data, cities)
    charts = generate_visualizations(data, project_root / "visualizations")
    result = {
        "raw_data": raw, "cleaned_data": clean, "analysis_data": data,
        "cleaning_summary": cleaning, "statistics": stats, "city_summary": cities,
        "top_five": top, "support_students": support, "correlations": correlations,
        "insights": insights, "chart_paths": charts,
    }
    if print_summary:
        print("\nSTUDENT PERFORMANCE DATA ANALYSIS\n" + "=" * 45)
        print(f"Raw shape: {raw.shape}; cleaned shape: {clean.shape}")
        print(f"Missing cells before/after: {cleaning['missing_total_before']}/{cleaning['missing_total_after']}")
        print(f"Duplicate rows removed: {cleaning['duplicates_removed']}")
        print("\nStatistics:\n", stats.to_string(index=False))
        print("\nCity summary:\n", cities.to_string(index=False))
        print("\nTop five:\n", top.to_string(index=False))
        print("\nAcademic support:\n", support.to_string(index=False))
        print("\nCorrelations:\n", correlations.to_string())
        print("\nInsights:")
        for i, insight in enumerate(insights, 1):
            print(f"{i}. {insight}")
        print("\nCharts saved:", *[str(p.relative_to(project_root)) for p in charts], sep="\n- ")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze the student performance CSV dataset.")
    parser.add_argument("--project-root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    run_analysis(args.project_root, print_summary=True)


if __name__ == "__main__":
    main()
