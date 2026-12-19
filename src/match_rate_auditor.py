import csv
from dataclasses import dataclass
from typing import Dict, List


@dataclass
class AlignmentReport:
    total_rows: int
    matched_rows: int
    match_rate_pct: float
    disagreements: List[Dict[str, str]]
    is_calibrated: bool


def evaluate_judge_alignment(
    csv_path: str,
    human_col: str = "human_verdict",
    judge_col: str = "judge_verdict_v1",
    target_threshold: float = 85.0,
) -> AlignmentReport:
    """
    Compare human ground-truth labels against automated LLM-as-a-Judge labels
    and surface every disagreement row for rubric calibration.
    """
    total = 0
    matched = 0
    disagreements: List[Dict[str, str]] = []

    with open(csv_path, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            total += 1
            human = row[human_col].strip().upper()
            judge = row[judge_col].strip().upper()

            if human == judge:
                matched += 1
            else:
                disagreements.append(
                    {
                        "example_id": row["example_id"],
                        "category": row["category"],
                        "human": human,
                        "judge": judge,
                        "note": row["human_failure_note"],
                    }
                )

    match_rate = round((matched / total) * 100, 2) if total > 0 else 0.0
    return AlignmentReport(
        total_rows=total,
        matched_rows=matched,
        match_rate_pct=match_rate,
        disagreements=disagreements,
        is_calibrated=match_rate >= target_threshold,
    )


if __name__ == "__main__":
    report = evaluate_judge_alignment("data/golden_dataset_m2.csv", target_threshold=85.0)
    print(f"Total Rows:         {report.total_rows}")
    print(f"Matched Rows:       {report.matched_rows}")
    print(f"Match Rate:         {report.match_rate_pct}%")
    print(f"Calibrated (>=85%): {report.is_calibrated}\n")

    if report.disagreements:
        print("=== DISAGREEMENTS TO CALIBRATE ===")
        for d in report.disagreements:
            print(
                f"[{d['example_id']} | {d['category']}] "
                f"Human={d['human']} vs Judge={d['judge']} -> {d['note']}"
            )
