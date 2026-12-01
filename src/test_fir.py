import cocotb

from golden_model import fir_golden_model
from logger import save_test_log
from helpers import run_fir_once


@cocotb.test()
async def test_step1_smoke(dut):
    """Part 1 smoke test: clock, reset, 16-location memories, start, and done."""
    raw_inputs = [1] * 16
    in_mem, out_mem, transactions, done_val = await run_fir_once(dut, raw_inputs)

    save_test_log(
        filename="step1_smoke.log",
        title="Step 1 - Part 1 Smoke Test (Cocotb Setup & Memory Models)",
        in_mem=in_mem,
        out_mem=out_mem,
        transactions=transactions,
        done_val=done_val,
    )

    dut._log.info(f"Input    in_mem  = {in_mem}")
    dut._log.info(f"Captured out_mem = {out_mem}")
    assert done_val == 1, "Expected done == 1 after completion"
    assert all(v is not None for v in out_mem), f"Missing writes in out_mem: {out_mem}"


@cocotb.test()
async def test_step2_golden_model(dut):
    """Part 2 check: compare RTL outputs against independent Python golden model."""
    raw_inputs = [1] * 16
    in_mem, out_mem, transactions, done_val = await run_fir_once(dut, raw_inputs)
    expected = fir_golden_model(in_mem)

    save_test_log(
        filename="step2_golden_model.log",
        title="Step 2 - Part 2 Golden Model Verification",
        in_mem=in_mem,
        expected=expected,
        out_mem=out_mem,
        transactions=transactions,
        done_val=done_val,
    )

    dut._log.info(f"Input    in_mem  = {in_mem}")
    dut._log.info(f"Expected out_mem = {expected}")
    dut._log.info(f"Captured out_mem = {out_mem}")
    assert done_val == 1, "Expected done == 1 after completion"
    assert all(v is not None for v in out_mem), f"Missing writes in out_mem: {out_mem}"
    assert out_mem == expected, f"Mismatch! expected={expected}, actual={out_mem}"
