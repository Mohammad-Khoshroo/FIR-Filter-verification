"""Generate matplotlib comparison plots from Cocotb simulation results."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT_DIR / "results"
RESULTS_JSON = RESULTS_DIR / "step3_results.json"


def load_results(path: Path = RESULTS_JSON) -> list[dict]:
    if not path.exists():
        raise FileNotFoundError(
            f"Results file not found: {path}. Run 'make' first to collect Cocotb data."
        )
    return json.loads(path.read_text(encoding="utf-8"))


def plot_single_test(entry: dict, out_path: Path) -> None:
    """Plot Expected vs Actual output samples for one test case."""
    indices = list(range(entry["num_samples"]))
    expected = entry["expected"]
    actual = entry["actual"]
    metric = entry.get("metric", "y[n]")
    y_label = "Cycle Latency (cycles)" if metric == "cycles" else "Output Sample Value (16-bit signed)"

    fig, ax = plt.subplots(figsize=(8.5, 4.6), dpi=300)

    ax.plot(
        indices,
        expected,
        marker="o",
        markersize=6,
        linewidth=2.0,
        color="#1f77b4",
        label="Expected (Golden Model)",
    )
    ax.plot(
        indices,
        actual,
        marker="x",
        markersize=7,
        linestyle="--",
        linewidth=1.8,
        color="#d62728" if entry["status"] == "FAIL" else "#2ca02c",
        label="Actual (RTL Output)",
    )

    mismatches = [i for i in indices if expected[i] != actual[i]]
    if mismatches:
        for i in mismatches:
            ax.vlines(
                i,
                min(expected[i], actual[i]),
                max(expected[i], actual[i]),
                colors="#ff7f0e",
                linestyles=":",
                linewidth=1.2,
            )
        ax.scatter(
            mismatches,
            [actual[i] for i in mismatches],
            s=90,
            facecolors="none",
            edgecolors="#d62728",
            linewidths=1.5,
            zorder=5,
            label=f"Mismatch ({len(mismatches)} samples)",
        )

    ax.set_title(
        f"{entry['test_name']} — {entry['status']} ({entry['matches']}/{entry['num_samples']} matches)",
        fontsize=11,
        fontweight="bold",
    )
    ax.set_xlabel("Sample Index (n)", fontsize=10)
    ax.set_ylabel(y_label, fontsize=10)
    ax.set_xticks(indices)
    ax.grid(True, linestyle="--", alpha=0.45)
    ax.legend(loc="best", frameon=True)
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


def plot_overview(records: list[dict], out_path: Path) -> None:
    """Plot a multi-panel summary comparing Expected vs Actual across key patterns."""
    selected_names = [
        "test_step3_constant_positive",
        "test_step3_impulse",
        "test_step3_positive_and_negative",
        "test_step3_overflow_wraparound",
        "test_step3_random_seeded",
        "test_step3_back_to_back_no_reset",
    ]
    by_name = {r["test_name"]: r for r in records}
    chosen = [by_name[name] for name in selected_names if name in by_name]
    if not chosen:
        return

    cols = 2
    rows = (len(chosen) + 1) // 2
    fig, axes = plt.subplots(rows, cols, figsize=(12, 3.6 * rows), dpi=300)
    axes_flat = axes.flatten()

    for ax, entry in zip(axes_flat, chosen):
        indices = list(range(entry["num_samples"]))
        expected = entry["expected"]
        actual = entry["actual"]
        ax.plot(indices, expected, marker="o", markersize=4, linewidth=1.6, label="Expected")
        ax.plot(
            indices,
            actual,
            marker="x",
            markersize=5,
            linestyle="--",
            linewidth=1.4,
            color="#d62728" if entry["status"] == "FAIL" else "#2ca02c",
            label="Actual",
        )
        ax.set_title(f"{entry['test_name']} [{entry['status']}]", fontsize=9.5, fontweight="bold")
        ax.set_xlabel("Sample Index (n)", fontsize=8.5)
        ax.set_ylabel("Output y[n]", fontsize=8.5)
        ax.set_xticks(indices)
        ax.tick_params(labelsize=8)
        ax.grid(True, linestyle="--", alpha=0.4)
        ax.legend(fontsize=8, loc="best")

    for ax in axes_flat[len(chosen) :]:
        ax.axis("off")

    fig.suptitle("FIRFilter Verification: Expected vs Actual Outputs", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


def main() -> None:
    records = load_results()
    by_name = {r["test_name"]: r for r in records}

    generated: list[Path] = []
    targets = [
        ("test_step3_random_seeded", "plot_random_seeded.png"),
        ("test_step3_impulse", "plot_impulse.png"),
        ("test_step3_back_to_back_no_reset", "plot_mismatch_no_reset.png"),
    ]
    for test_name, img_name in targets:
        if test_name in by_name:
            out_path = RESULTS_DIR / img_name
            plot_single_test(by_name[test_name], out_path)
            generated.append(out_path)

    overview_path = RESULTS_DIR / "plot_overview.png"
    plot_overview(records, overview_path)
    generated.append(overview_path)

    for path in generated:
        print(f"Saved plot: {path}")


if __name__ == "__main__":
    main()
