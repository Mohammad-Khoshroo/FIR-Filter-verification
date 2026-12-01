import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer

from golden_model import fir_golden_model
from logger import save_suite_results
from memory_model import MemoryModels

NUM_SAMPLES = 16
EXPECTED_READ_TO_WRITE_CYCLES = 17  # 1 Loadx cycle + 16 Cal cycles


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


async def run_fir_once(
    dut, raw_inputs: list[int], period_ns: int = 10
) -> tuple[list[int], list[int | None], list[dict], int]:
    """Run one complete 16-sample FIR transaction and return captured results."""
    mem = MemoryModels(raw_inputs, size=NUM_SAMPLES)
    clk_task = cocotb.start_soon(Clock(dut.clk, period_ns, unit="ns").start())
    mem_task = None
    try:
        await reset_dut(dut)
        mem_task = cocotb.start_soon(mem.run(dut))
        await start_and_wait_done(dut)
    finally:
        if mem_task is not None:
            mem_task.cancel()
        clk_task.cancel()

    return mem.in_mem, mem.out_mem, mem.transactions, int(dut.done.value)


async def run_fir_back_to_back_no_reset(
    dut, first_inputs: list[int], second_inputs: list[int], period_ns: int = 10
) -> tuple[list[int], list[int | None], list[dict], int]:
    """Run two back-to-back FIR executions without resetting between them."""
    mem1 = MemoryModels(first_inputs, size=NUM_SAMPLES)
    mem2 = MemoryModels(second_inputs, size=NUM_SAMPLES)
    clk_task = cocotb.start_soon(Clock(dut.clk, period_ns, unit="ns").start())
    mem_task = None
    try:
        await reset_dut(dut)
        mem_task = cocotb.start_soon(mem1.run(dut))
        await start_and_wait_done(dut)
        mem_task.cancel()

        # Second run started via 'start' without asserting 'rst'
        mem_task = cocotb.start_soon(mem2.run(dut))
        await start_and_wait_done(dut)
    finally:
        if mem_task is not None:
            mem_task.cancel()
        clk_task.cancel()

    return mem2.in_mem, mem2.out_mem, mem2.transactions, int(dut.done.value)


def _record_and_check(
    dut,
    test_name: str,
    description: str,
    in_mem: list[int],
    expected: list[int],
    actual: list[int | None],
    transactions: list[dict],
    done_val: int,
    records: list[dict] | None,
    metric: str = "y[n]",
) -> None:
    """Common automated checker, logger, and assertion block."""
    read_addrs = [tx["addr"] for tx in transactions if tx["op"] == "READ"]
    write_addrs = [tx["addr"] for tx in transactions if tx["op"] == "WRITE"]

    matches = sum(1 for e, a in zip(expected, actual) if e == a)
    passed = (
        done_val == 1
        and read_addrs == list(range(NUM_SAMPLES))
        and write_addrs == list(range(NUM_SAMPLES))
        and actual == expected
    )
    status = "PASS" if passed else "FAIL"

    if records is not None:
        records.append(
            {
                "test_name": test_name,
                "description": description,
                "metric": metric,
                "inputs": in_mem,
                "expected": expected,
                "actual": actual,
                "num_samples": NUM_SAMPLES,
                "matches": matches,
                "status": status,
                "transactions": transactions,
            }
        )
        save_suite_results(records, prefix="step3")

    dut._log.info(
        f"SUMMARY | {test_name} | samples={NUM_SAMPLES} | matches={matches}/{NUM_SAMPLES} | status={status}"
    )

    assert done_val == 1, f"[{test_name}] Expected done == 1 after completion"
    assert read_addrs == list(range(NUM_SAMPLES)), (
        f"[{test_name}] Read address sequence mismatch: {read_addrs}"
    )
    assert write_addrs == list(range(NUM_SAMPLES)), (
        f"[{test_name}] Write address sequence mismatch: {write_addrs}"
    )
    assert actual == expected, (
        f"[{test_name}] Mismatch! expected={expected}, actual={actual}"
    )


async def verify_fir_case(
    dut,
    test_name: str,
    description: str,
    raw_inputs: list[int],
    records: list[dict] | None = None,
) -> None:
    """Run FIRFilter on raw_inputs, check against golden model, and log results."""
    in_mem, out_mem, transactions, done_val = await run_fir_once(dut, raw_inputs)
    expected = fir_golden_model(in_mem)
    _record_and_check(
        dut, test_name, description, in_mem, expected, out_mem, transactions, done_val, records
    )


async def verify_back_to_back_no_reset(
    dut,
    test_name: str,
    description: str,
    first_inputs: list[int],
    second_inputs: list[int],
    records: list[dict] | None = None,
) -> None:
    """Verify whether a second run without rst starts with zero history as specified."""
    in_mem, out_mem, transactions, done_val = await run_fir_back_to_back_no_reset(
        dut, first_inputs, second_inputs
    )
    expected = fir_golden_model(in_mem)
    _record_and_check(
        dut, test_name, description, in_mem, expected, out_mem, transactions, done_val, records
    )


async def verify_tap_cycle_latency(
    dut,
    test_name: str,
    description: str,
    raw_inputs: list[int],
    records: list[dict] | None = None,
) -> None:
    """Verify every output sample takes 1 Loadx + 16 Cal = 17 cycles from READ to WRITE."""
    in_mem, _, transactions, done_val = await run_fir_once(dut, raw_inputs)
    reads = [tx["cycle"] for tx in transactions if tx["op"] == "READ"]
    writes = [tx["cycle"] for tx in transactions if tx["op"] == "WRITE"]
    actual_latencies = [w - r for r, w in zip(reads, writes)]
    expected_latencies = [EXPECTED_READ_TO_WRITE_CYCLES] * NUM_SAMPLES
    _record_and_check(
        dut,
        test_name,
        description,
        in_mem,
        expected_latencies,
        actual_latencies,
        transactions,
        done_val,
        records,
        metric="cycles",
    )
