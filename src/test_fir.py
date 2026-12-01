import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer


def to_signed_16(val: int) -> int:
    """Convert a 16-bit value to signed two's-complement Python int."""
    val &= 0xFFFF
    return val - 0x10000 if (val & 0x8000) else val


def to_unsigned_16(val: int) -> int:
    """Mask an integer to its 16-bit two's-complement bit pattern."""
    return val & 0xFFFF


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
    Python model of the 16-location input and output memories (replacing Memory.sv):
    - On readMem == 1: drive xBus with in_mem[xAddress]
    - On writeMem == 1: capture Result into out_mem[yAddress]
    """
    cycle = 0
    while True:
        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")
        cycle += 1

        if int(dut.readMem.value) == 1:
            x_addr = dut.xAddress.value.to_unsigned()
            sample = to_signed_16(in_mem[x_addr])
            dut.xBus.value = to_unsigned_16(sample)
            transactions.append(
                {"cycle": cycle, "op": "READ", "addr": x_addr, "value": sample}
            )
            dut._log.info(f"[Cycle {cycle:3d}] READ  xAddress={x_addr:2d} -> xBus={sample}")

        if int(dut.writeMem.value) == 1:
            y_addr = dut.yAddress.value.to_unsigned()
            result = dut.Result.value.to_signed()
            out_mem[y_addr] = result
            transactions.append(
                {"cycle": cycle, "op": "WRITE", "addr": y_addr, "value": result}
            )
            dut._log.info(f"[Cycle {cycle:3d}] WRITE yAddress={y_addr:2d} <- Result={result}")


async def start_and_wait_done(dut, timeout_cycles: int = 1000) -> None:
    """Apply start pulse (1 -> 0, like FIR_TB) and monitor done until high."""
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


@cocotb.test()
async def test_smoke_part1(dut):
    """Part 1 smoke test: clock, reset, 16-location memories, start, and done."""
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    in_mem = [1] * 16
    out_mem: list[int | None] = [None] * 16
    transactions: list[dict] = []

    await reset_dut(dut)
    mem_task = cocotb.start_soon(memory_models(dut, in_mem, out_mem, transactions))

    await start_and_wait_done(dut)
    mem_task.cancel()

    dut._log.info(f"Captured out_mem = {out_mem}")
    assert int(dut.done.value) == 1, "Expected done == 1 after completion"
    assert all(v is not None for v in out_mem), f"Missing writes in out_mem: {out_mem}"
