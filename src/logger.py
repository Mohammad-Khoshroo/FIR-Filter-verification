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
