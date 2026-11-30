import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "есептер_мен_нәтижелер"


# Тапсырма 19: Continuous Testing блок-схемасы мен Pipeline Run салыстыру графигін салу
def draw_continuous_testing_diagram() -> None:
    fig, ax = plt.subplots(figsize=(10.5, 3.6))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 3.6)
    ax.axis("off")

    nodes = [
        (0.3, 1.45, 1.55, 1.1, "1. Git Push\n(Commit / PR)", "#2563EB"),
        (2.25, 1.45, 1.55, 1.1, "2. Build Stage\n(compileall)", "#0891B2"),
        (4.2, 1.45, 1.75, 1.1, "3. Unit Tests &\nCoverage (99%)", "#7C3AED"),
        (6.35, 1.45, 1.75, 1.1, "4. Static Analysis\n(Ruff/Bandit/Pylint)", "#D97706"),
        (8.5, 1.45, 1.65, 1.1, "5. Quality Gate\n(>=85%, 0 Err)", "#059669"),
        (10.5, 1.45, 1.25, 1.1, "6. Deploy\n(Staging)", "#16A34A"),
    ]

    for x, y, w, h, label, color in nodes:
        box = mpatches.FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.12,rounding_size=0.18",
            facecolor=color, edgecolor="#0F172A", linewidth=1.4,
        )
        ax.add_patch(box)
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", color="white", fontsize=9.2, fontweight="bold")

    arrow_pairs = [(1.85, 2.25), (3.80, 4.20), (5.95, 6.35), (8.10, 8.50), (10.15, 10.50)]
    for x1, x2 in arrow_pairs:
        ax.annotate("", xy=(x2, 2.0), xytext=(x1, 2.0), arrowprops={"arrowstyle": "->", "lw": 2.0, "color": "#1E293B"})

    # Кері байланыс (Feedback Loop on Failure)
    fail_box = mpatches.FancyBboxPatch(
        (4.3, 0.25), 5.6, 0.65,
        boxstyle="round,pad=0.08,rounding_size=0.14",
        facecolor="#FEE2E2", edgecolor="#DC2626", linewidth=1.4,
    )
    ax.add_patch(fail_box)
    ax.text(
        7.1, 0.57,
        "Pipeline Failure (Feedback Loop): Deploy бұғатталады -> Әзірлеушіге есеп пен Artifact жіберіледі",
        ha="center", va="center", color="#991B1B", fontsize=8.8, fontweight="bold",
    )
    ax.annotate("", xy=(1.05, 1.43), xytext=(4.3, 0.57), arrowprops={"arrowstyle": "->", "lw": 1.6, "ls": "--", "color": "#DC2626"})
    ax.annotate("", xy=(9.3, 0.92), xytext=(9.3, 1.45), arrowprops={"arrowstyle": "->", "lw": 1.6, "ls": "--", "color": "#DC2626"})

    ax.set_title("LogisticsApp Continuous Testing және CI/CD конвейерінің архитектурасы", fontsize=12, fontweight="bold", pad=8)
    fig.tight_layout()
    fig.savefig(REPORTS_DIR / "19_тапсырма_схема_continuous_testing.png", dpi=220)
    plt.close(fig)


def draw_pipeline_runs_chart() -> None:
    run1 = json.loads((REPORTS_DIR / "11_12_тапсырма_Run1_бастапқы_pipeline.json").read_text(encoding="utf-8"))
    run2 = json.loads((REPORTS_DIR / "13_14_тапсырма_Run2_failed_pipeline.json").read_text(encoding="utf-8"))
    run3 = json.loads((REPORTS_DIR / "15_16_тапсырма_Run3_түзетілген_pipeline.json").read_text(encoding="utf-8"))

    labels = ["Run #1\n(Бастапқы таза код)", "Run #2\n(Әдейі енгізілген қате)", "Run #3\n(Қате түзетілген соң)"]
    passed = [
        run1["quality_gate"]["total_tests"] - run1["quality_gate"]["failed_tests"],
        run2["quality_gate"]["total_tests"] - run2["quality_gate"]["failed_tests"],
        run3["quality_gate"]["total_tests"] - run3["quality_gate"]["failed_tests"],
    ]
    failed = [
        run1["quality_gate"]["failed_tests"],
        run2["quality_gate"]["failed_tests"],
        run3["quality_gate"]["failed_tests"],
    ]
    cov = [
        run1["quality_gate"]["coverage_percent"],
        run2["quality_gate"]["coverage_percent"],
        run3["quality_gate"]["coverage_percent"],
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.8, 4.3))
    x = np.arange(len(labels))
    w = 0.34
    b1 = ax1.bar(x - w / 2, passed, w, label="Өткен Unit тесттер", color="#16A34A")
    b2 = ax1.bar(x + w / 2, failed, w, label="Құлаған Unit тесттер", color="#DC2626")
    ax1.set_title("Pipeline іске қосуларындағы Unit Test нәтижелері", fontsize=11, fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=9)
    ax1.set_ylim(0, 18)
    ax1.grid(axis="y", linestyle="--", alpha=0.45)
    ax1.legend(fontsize=8.5)
    for r in list(b1) + list(b2):
        h = r.get_height()
        ax1.text(r.get_x() + r.get_width() / 2, h + 0.35, f"{int(h)}", ha="center", va="bottom", fontsize=9, fontweight="bold")

    qg_colors = ["#16A34A", "#DC2626", "#16A34A"]
    bars2 = ax2.bar(labels, cov, color=qg_colors, width=0.45)
    ax2.axhline(85.0, color="#1E293B", linestyle="--", linewidth=1.4, label="Quality Gate шегі (85%)")
    ax2.set_title("Test Coverage (%) және Quality Gate мәртебесі", fontsize=11, fontweight="bold")
    ax2.set_ylim(0, 118)
    ax2.grid(axis="y", linestyle="--", alpha=0.45)
    ax2.legend(fontsize=8.5, loc="lower right")
    statuses = ["GATE: PASS", "GATE: FAIL\n(Deploy Blocked)", "GATE: PASS"]
    for idx, r in enumerate(bars2):
        h = r.get_height()
        ax2.text(r.get_x() + r.get_width() / 2, h + 2.0, f"{h:.1f}%\n{statuses[idx]}", ha="center", va="bottom", fontsize=8.3, fontweight="bold")

    fig.tight_layout()
    fig.savefig(REPORTS_DIR / "14_16_тапсырма_график_pipeline_runs.png", dpi=220)
    plt.close(fig)


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    draw_continuous_testing_diagram()
    draw_pipeline_runs_chart()
    print("Continuous Testing diagram & Pipeline charts generated.")


if __name__ == "__main__":
    main()
