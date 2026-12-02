# Student Performance Dashboard

A small portfolio-ready data analysis project using **pandas** and **Matplotlib**. It analyzes a sample student score dataset, ranks students by their average across three subjects, and creates a dashboard image.

> The included student records are fictional sample data for demonstration.

## Dashboard preview

Run the project to generate `outputs/student_dashboard.png`. The dashboard includes:

- Average score by subject
- Top 10 students by average score
- Distribution of student averages
- Attendance compared with average score

![Student performance dashboard](outputs/student_dashboard.png)

## Run locally

```bash
python -m pip install -r requirements.txt
python main.py
```

The script prints the class average and top five students, and creates:

- `outputs/student_rankings.csv` — all students sorted by average score
- `outputs/student_dashboard.png` — the four-chart dashboard

Use your own CSV with the required columns (`student_id`, `student_name`, `math`, `science`, `english`, `attendance_rate`):

```bash
python main.py --input path/to/your_scores.csv --output-dir outputs
```

Scores and attendance must be numeric percentages from 0 to 100. Student IDs must be unique.
