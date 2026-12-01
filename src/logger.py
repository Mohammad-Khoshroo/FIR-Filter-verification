import json
from pathlib import Path

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"


def save_test_log(
    filename: str,
    title: str,
    in_mem: list[int],
    out_mem: list[int | None],
    transactions: list[dict],
    done_val: int,
    expected: list[int] | None = None,
) -> Path:
    """Write a readable verification and memory-transaction log to results/."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    lines = [
        "========================================================================",
        title,
        "========================================================================",
        f"Inputs   x[0..15] : {in_mem}",
    ]

    if expected is not None:
        matches = sum(1 for e, a in zip(expected, out_mem) if e == a)
        status = "PASS" if (done_val == 1 and out_mem == expected) else "FAIL"
        lines.extend(
            [
                f"Expected y[0..15] : {expected}",
                f"Actual   y[0..15] : {out_mem}",
                f"Matches           : {matches}/{len(expected)}",
                f"done              : {done_val}",
                f"Status            : {status}",
                "",
                "Sample-by-Sample Comparison:",
                "  Idx |   Input | Expected |   Actual | Match",
                "  ----+---------+----------+----------+------",
            ]
        )
        for idx, (x_v, exp_v, act_v) in enumerate(zip(in_mem, expected, out_mem)):
            ok = "PASS" if exp_v == act_v else "FAIL"
            lines.append(f"  {idx:3d} | {x_v:7d} | {exp_v:8d} | {str(act_v):>8s} | {ok}")
    else:
        lines.extend(
            [
                f"Outputs  y[0..15] : {out_mem}",
                f"done              : {done_val}",
            ]
        )

    lines.extend(["", "Memory Transactions:"])
    for tx in transactions:
        addr_name = "xAddress" if tx["op"] == "READ" else "yAddress"
        val_name = "xBus  " if tx["op"] == "READ" else "Result"
        lines.append(
            f"  Cycle {tx['cycle']:3d} | {tx['time_ns']:7.1f} ns | "
            f"{tx['op']:5s} | {addr_name}={tx['addr']:2d} | {val_name}={tx['value']:6d}"
        )
    lines.append("")

    out_path = RESULTS_DIR / filename
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path


def save_suite_results(records: list[dict], prefix: str = "step3") -> None:
    """Persist multi-test verification log, markdown summary table, and JSON data."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    (RESULTS_DIR / f"{prefix}_results.json").write_text(
        json.dumps(records, indent=2), encoding="utf-8"
    )

    log_lines = [
        "================================================================================",
        "Step 3 - Functional Verification & Automated Checking Log",
        "================================================================================",
        "",
    ]
    for entry in records:
        metric = entry.get("metric", "Output y")
        log_lines.extend(
            [
                f"### Test: {entry['test_name']} ({entry['description']})",
                f"Inputs   x[0..15] : {entry['inputs']}",
                f"Expected ({metric}) : {entry['expected']}",
                f"Actual   ({metric}) : {entry['actual']}",
                f"Matches           : {entry['matches']}/{entry['num_samples']} | Status: {entry['status']}",
                "Memory Transactions:",
            ]
        )
        for tx in entry["transactions"]:
            addr_name = "xAddress" if tx["op"] == "READ" else "yAddress"
            val_name = "xBus  " if tx["op"] == "READ" else "Result"
            log_lines.append(
                f"  Cycle {tx['cycle']:3d} | {tx['time_ns']:8.1f} ns | "
                f"{tx['op']:5s} | {addr_name}={tx['addr']:2d} | {val_name}={tx['value']:6d}"
            )
        log_lines.append("")

    (RESULTS_DIR / f"{prefix}_functional.log").write_text(
        "\n".join(log_lines), encoding="utf-8"
    )

    md_lines = [
        "# Step 3 — Functional Verification Summary",
        "",
        "| Test Name | Pattern Description | Output Samples | Matches | Status |",
        "| :--- | :--- | :---: | :---: | :---: |",
    ]
    for entry in records:
        md_lines.append(
            f"| `{entry['test_name']}` | {entry['description']} | "
            f"{entry['num_samples']} | {entry['matches']} | **{entry['status']}** |"
        )

    md_lines.extend(["", "## Sample-by-Sample Details", ""])
    for entry in records:
        metric = entry.get("metric", "y[n]")
        md_lines.extend(
            [
                f"### `{entry['test_name']}` — {entry['status']}",
                "",
                f"| Index `n` | Input `x[n]` | Expected `{metric}` | Actual `{metric}` | Match |",
                "| :---: | :---: | :---: | :---: | :---: |",
            ]
        )
        for idx in range(entry["num_samples"]):
            x_v = entry["inputs"][idx]
            exp_v = entry["expected"][idx]
            act_v = entry["actual"][idx]
            ok = "PASS" if exp_v == act_v else "FAIL"
            md_lines.append(f"| {idx} | {x_v} | {exp_v} | {act_v} | {ok} |")
        md_lines.append("")

    (RESULTS_DIR / f"{prefix}_summary.md").write_text(
        "\n".join(md_lines), encoding="utf-8"
    )
