import random

import cocotb

from golden_model import fir_golden_model
from helpers import (
    NUM_SAMPLES,
    run_fir_once,
    verify_back_to_back_no_reset,
    verify_fir_case,
    verify_tap_cycle_latency,
)
from logger import save_test_log

RANDOM_SEED = 1405
STEP3_RECORDS: list[dict] = []


@cocotb.test()
async def test_step1_smoke(dut):
    """Part 1 smoke test: clock, reset, 16-location memories, start, and done."""
    raw_inputs = [1] * NUM_SAMPLES
    in_mem, out_mem, transactions, done_val = await run_fir_once(dut, raw_inputs)

    save_test_log(
        filename="step1_smoke.log",
        title="Step 1 - Part 1 Smoke Test (Cocotb Setup & Memory Models)",
        in_mem=in_mem,
        out_mem=out_mem,
        transactions=transactions,
        done_val=done_val,
    )

    assert done_val == 1, "Expected done == 1 after completion"
    assert all(v is not None for v in out_mem), f"Missing writes in out_mem: {out_mem}"


@cocotb.test()
async def test_step2_golden_model(dut):
    """Part 2 check: compare RTL outputs against independent Python golden model."""
    raw_inputs = [1] * NUM_SAMPLES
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

    assert done_val == 1, "Expected done == 1 after completion"
    assert all(v is not None for v in out_mem), f"Missing writes in out_mem: {out_mem}"
    assert out_mem == expected, f"Mismatch! expected={expected}, actual={out_mem}"


@cocotb.test()
async def test_step3_constant_positive(dut):
    """Part 3: constant positive samples."""
    await verify_fir_case(
        dut,
        test_name="test_step3_constant_positive",
        description="Constant positive samples (all 25s)",
        raw_inputs=[25] * NUM_SAMPLES,
        records=STEP3_RECORDS,
    )


@cocotb.test()
async def test_step3_constant_negative(dut):
    """Part 3: constant negative samples."""
    await verify_fir_case(
        dut,
        test_name="test_step3_constant_negative",
        description="Constant negative samples (all -25s)",
        raw_inputs=[-25] * NUM_SAMPLES,
        records=STEP3_RECORDS,
    )


@cocotb.test()
async def test_step3_impulse(dut):
    """Part 3: unit impulse [1, 0, ..., 0] verifying every tap coefficient h[0..15]."""
    await verify_fir_case(
        dut,
        test_name="test_step3_impulse",
        description="Unit impulse [1, 0, ..., 0]",
        raw_inputs=[1] + [0] * (NUM_SAMPLES - 1),
        records=STEP3_RECORDS,
    )


@cocotb.test()
async def test_step3_positive_and_negative(dut):
    """Part 3: mixed positive and negative samples."""
    samples = [12, -8, 25, -17, 40, -33, 5, -50, 18, -9, 31, -22, 14, -6, 27, -11]
    await verify_fir_case(
        dut,
        test_name="test_step3_positive_and_negative",
        description="Mixed positive and negative samples",
        raw_inputs=samples,
        records=STEP3_RECORDS,
    )


@cocotb.test()
async def test_step3_overflow_wraparound(dut):
    """Part 3: 16-bit signed extremes testing product truncation and modulo-2^16 wrap."""
    samples = [
        32767, -32768, 30000, -30000,
        25000, -25000, 16384, -16384,
        32767, 32767, -32768, -32768,
        12345, -23456, 31000, -31000,
    ]
    await verify_fir_case(
        dut,
        test_name="test_step3_overflow_wraparound",
        description="16-bit signed extremes (truncation & wrap-around)",
        raw_inputs=samples,
        records=STEP3_RECORDS,
    )


@cocotb.test()
async def test_step3_random_seeded(dut):
    """Part 3: random signed 16-bit samples with fixed seed for reproducibility."""
    rng = random.Random(RANDOM_SEED)
    samples = [rng.randint(-32768, 32767) for _ in range(NUM_SAMPLES)]
    await verify_fir_case(
        dut,
        test_name="test_step3_random_seeded",
        description=f"Random signed 16-bit samples (seed={RANDOM_SEED})",
        raw_inputs=samples,
        records=STEP3_RECORDS,
    )


@cocotb.test()
async def test_step3_back_to_back_no_reset(dut):
    """Part 3 bug-detection: second run via start without rst leaks stale history."""
    await verify_back_to_back_no_reset(
        dut,
        test_name="test_step3_back_to_back_no_reset",
        description="Back-to-back run without rst (Run1=[100]*16, Run2=[1]*16)",
        first_inputs=[100] * NUM_SAMPLES,
        second_inputs=[1] * NUM_SAMPLES,
        records=STEP3_RECORDS,
    )


@cocotb.test()
async def test_step3_tap_cycle_latency(dut):
    """Part 3 bug-detection: checks 16-tap MAC latency (detects incpntrC latch skip)."""
    await verify_tap_cycle_latency(
        dut,
        test_name="test_step3_tap_cycle_latency",
        description="Cycle latency check (READ-to-WRITE must be 17 cycles for all 16 taps)",
        raw_inputs=[1] * NUM_SAMPLES,
        records=STEP3_RECORDS,
    )
