# Execution notes

Run the analysis from the repository root:

```bash
python src/student_performance_analysis.py
python src/generate_report.py
```

The first command writes the ten required chart PNGs into `visualizations/`. The second command creates `reports/project_report.pdf`. The GitHub Actions workflow uses these same commands after a relevant source or dataset update.
