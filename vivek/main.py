"""Analyze student scores, print a leaderboard, and create a dashboard chart."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


SUBJECTS = ["math", "science", "english"]
REQUIRED_COLUMNS = ["student_id", "student_name", *SUBJECTS, "attendance_rate"]


def load_student_data(csv_path: Path) -> pd.DataFrame:
    """Load student records and validate the fields used in the analysis."""
    data = pd.read_csv(csv_path)
    missing_columns = sorted(set(REQUIRED_COLUMNS) - set(data.columns))
    if missing_columns:
        raise ValueError(f"CSV is missing required columns: {', '.join(missing_columns)}")
    if data.empty:
        raise ValueError("CSV contains no student records.")
    if data["student_id"].isna().any() or data["student_id"].duplicated().any():
        raise ValueError("student_id values must be present and unique.")
    if data["student_name"].isna().any():
        raise ValueError("student_name values must be present.")

    for column in [*SUBJECTS, "attendance_rate"]:
        data[column] = pd.to_numeric(data[column], errors="coerce")
        if data[column].isna().any():
            raise ValueError(f"{column} must contain valid numeric values.")
        if not data[column].between(0, 100).all():
            raise ValueError(f"{column} values must be between 0 and 100.")

    data["average_score"] = data[SUBJECTS].mean(axis=1)
    data["rank"] = data["average_score"].rank(method="min", ascending=False).astype(int)
    data["performance"] = pd.cut(
        data["average_score"],
        bins=[-0.01, 70, 80, 90, 100.01],
        labels=["Needs support", "Satisfactory", "Strong", "Excellent"],
        right=False,
    )
    return data.sort_values(
        ["average_score", "attendance_rate", "student_name"],
        ascending=[False, False, True],
    ).reset_index(drop=True)


def create_dashboard(data: pd.DataFrame, output_path: Path) -> None:
    """Save a four-panel overview of scores and attendance."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    figure, axes = plt.subplots(2, 2, figsize=(13, 9))
    figure.suptitle("Student Performance Dashboard", fontsize=18, fontweight="bold")

    subject_means = data[SUBJECTS].mean().sort_values(ascending=False)
    axes[0, 0].bar(subject_means.index.str.title(), subject_means.values, color="#3b82f6")
    axes[0, 0].set_title("Average score by subject")
    axes[0, 0].set_ylabel("Average score (%)")
    axes[0, 0].set_ylim(0, 100)

    top_students = data.head(10).sort_values("average_score")
    axes[0, 1].barh(
        top_students["student_name"],
        top_students["average_score"],
        color="#10b981",
    )
    axes[0, 1].set_title("Top 10 students")
    axes[0, 1].set_xlabel("Average score (%)")
    axes[0, 1].set_xlim(0, 100)

    axes[1, 0].hist(data["average_score"], bins=8, color="#8b5cf6", edgecolor="white")
    axes[1, 0].set_title("Distribution of student averages")
    axes[1, 0].set_xlabel("Average score (%)")
    axes[1, 0].set_ylabel("Number of students")

    axes[1, 1].scatter(
        data["attendance_rate"],
        data["average_score"],
        color="#f97316",
        alpha=0.8,
        edgecolors="white",
    )
    axes[1, 1].set_title("Attendance vs. average score")
    axes[1, 1].set_xlabel("Attendance (%)")
    axes[1, 1].set_ylabel("Average score (%)")
    axes[1, 1].set_xlim(0, 105)
    axes[1, 1].set_ylim(0, 105)

    figure.tight_layout(rect=(0, 0, 1, 0.96))
    figure.savefig(output_path, dpi=160, bbox_inches="tight")
    plt.close(figure)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Analyze student performance from a CSV file."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path(__file__).with_name("student_scores.csv"),
        help="Path to the student scores CSV.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).with_name("outputs"),
        help="Directory for the leaderboard CSV and dashboard image.",
    )
    args = parser.parse_args()

    data = load_student_data(args.input)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    leaderboard_path = args.output_dir / "student_rankings.csv"
    dashboard_path = args.output_dir / "student_dashboard.png"

    data.to_csv(leaderboard_path, index=False, float_format="%.2f")
    create_dashboard(data, dashboard_path)

    top_student = data.iloc[0]
    print(f"Students analyzed: {len(data)}")
    print(f"Class average: {data['average_score'].mean():.2f}%")
    print(
        "Top performer: "
        f"{top_student['student_name']} "
        f"({top_student['average_score']:.2f}%, "
        f"attendance {top_student['attendance_rate']:.0f}%)"
    )
    print("\nTop 5 students:")
    print(
        data[["rank", "student_name", "average_score", "attendance_rate", "performance"]]
        .head(5)
        .to_string(index=False, formatters={"average_score": "{:.2f}%".format})
    )
    print(f"\nLeaderboard saved to: {leaderboard_path}")
    print(f"Dashboard saved to: {dashboard_path}")


if __name__ == "__main__":
    main()
