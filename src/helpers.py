import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer

from memory_model import MemoryModels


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
    mem = MemoryModels(raw_inputs)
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
