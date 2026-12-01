from pathlib import Path

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer
from cocotb.utils import get_sim_time

from golden_model import fir_golden_model
from utils import to_signed_16, to_unsigned_16

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"


async def reset_dut(dut, cycles: int = 3) -> None:
    """Apply and release reset (matching FIR_TB reset behavior)."""
    dut.rst.value = 1
    dut.start.value = 0
    dut.xBus.value = 0
    for _ in range(cycles):
        await RisingEdge(dut.clk)
    await Timer(1, unit="ns")
    dut.rst.value = 0
    await RisingEdge(dut.clk)


async def memory_models(
    dut, in_mem: list[int], out_mem: list[int | None], transactions: list[dict]
) -> None:
    """
    Python model of the 16-location input and output memories:
    - On readMem == 1: drive xBus with in_mem[xAddress]
    - On writeMem == 1: capture Result into out_mem[yAddress]
    """
    cycle = 0
    while True:
        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")
        cycle += 1
        time_ns = float(get_sim_time(unit="ns"))

        if int(dut.readMem.value) == 1:
            x_addr = dut.xAddress.value.to_unsigned()
            sample = to_signed_16(in_mem[x_addr])
            dut.xBus.value = to_unsigned_16(sample)
            transactions.append(
                {
                    "cycle": cycle,
                    "time_ns": time_ns,
                    "op": "READ",
                    "addr": x_addr,
                    "value": sample,
                }
            )
            dut._log.info(
                f"[Cycle {cycle:3d} | {time_ns:6.1f} ns] READ  xAddress={x_addr:2d} -> xBus={sample}"
            )

        if int(dut.writeMem.value) == 1:
            y_addr = dut.yAddress.value.to_unsigned()
            result = dut.Result.value.to_signed()
            out_mem[y_addr] = result
            transactions.append(
                {
                    "cycle": cycle,
                    "time_ns": time_ns,
                    "op": "WRITE",
                    "addr": y_addr,
                    "value": result,
                }
            )
            dut._log.info(
                f"[Cycle {cycle:3d} | {time_ns:6.1f} ns] WRITE yAddress={y_addr:2d} <- Result={result}"
            )


async def start_and_wait_done(dut, timeout_cycles: int = 1000) -> None:
    """Apply start pulse (1 -> 0) and monitor done until high."""
    dut.start.value = 1
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")
    dut.start.value = 0

    for _ in range(timeout_cycles):
        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")
        if int(dut.done.value) == 1:
            return
    raise TimeoutError("Timed out waiting for FIRFilter 'done' signal")


def save_step2_log(
    in_mem: list[int],
    expected: list[int],
    out_mem: list[int | None],
    transactions: list[dict],
    done_val: int,
) -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    matches = sum(1 for e, a in zip(expected, out_mem) if e == a)
    status = "PASS" if (done_val == 1 and out_mem == expected) else "FAIL"

    lines = [
        "========================================================================",
        "Step 2 - Part 2 Golden Model Verification",
        "========================================================================",
        f"Inputs   x[0..15] : {in_mem}",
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
    for idx, (x_v, exp_v, act_v) in enumerate(zip(in_mem, expected, out_mem)):
        ok = "PASS" if exp_v == act_v else "FAIL"
        lines.append(f"  {idx:3d} | {x_v:7d} | {exp_v:8d} | {str(act_v):>8s} | {ok}")

    lines.extend(["", "Memory Transactions:"])
    for tx in transactions:
        addr_name = "xAddress" if tx["op"] == "READ" else "yAddress"
        val_name = "xBus  " if tx["op"] == "READ" else "Result"
        lines.append(
            f"  Cycle {tx['cycle']:3d} | {tx['time_ns']:7.1f} ns | "
            f"{tx['op']:5s} | {addr_name}={tx['addr']:2d} | {val_name}={tx['value']:6d}"
        )
    lines.append("")
    (RESULTS_DIR / "step2_golden_model.log").write_text("\n".join(lines), encoding="utf-8")


@cocotb.test()
async def test_smoke_part1(dut):
    """Step 2 check: compare RTL outputs against independent Python golden model."""
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    in_mem = [1] * 16
    out_mem: list[int | None] = [None] * 16
    transactions: list[dict] = []

    await reset_dut(dut)
    mem_task = cocotb.start_soon(memory_models(dut, in_mem, out_mem, transactions))

    await start_and_wait_done(dut)
    mem_task.cancel()

    expected = fir_golden_model(in_mem)
    done_val = int(dut.done.value)
    save_step2_log(in_mem, expected, out_mem, transactions, done_val)

    dut._log.info(f"Input    in_mem  = {in_mem}")
    dut._log.info(f"Expected out_mem = {expected}")
    dut._log.info(f"Captured out_mem = {out_mem}")
    assert done_val == 1, "Expected done == 1 after completion"
    assert all(v is not None for v in out_mem), f"Missing writes in out_mem: {out_mem}"
    assert out_mem == expected, f"Mismatch! expected={expected}, actual={out_mem}"
