# Step 3 — Functional Verification Summary

| Test Name | Pattern Description | Output Samples | Matches | Status |
| :--- | :--- | :---: | :---: | :---: |
| `test_step3_constant_positive` | Constant positive samples (all 25s) | 16 | 16 | **PASS** |
| `test_step3_constant_negative` | Constant negative samples (all -25s) | 16 | 16 | **PASS** |
| `test_step3_impulse` | Unit impulse [1, 0, ..., 0] | 16 | 16 | **PASS** |
| `test_step3_positive_and_negative` | Mixed positive and negative samples | 16 | 16 | **PASS** |
| `test_step3_overflow_wraparound` | 16-bit signed extremes (truncation & wrap-around) | 16 | 16 | **PASS** |
| `test_step3_random_seeded` | Random signed 16-bit samples (seed=1405) | 16 | 16 | **PASS** |
| `test_step3_back_to_back_no_reset` | Back-to-back run without rst (Run1=[100]*16, Run2=[1]*16) | 16 | 1 | **FAIL** |
| `test_step3_tap_cycle_latency` | Cycle latency check (READ-to-WRITE must be 17 cycles for all 16 taps) | 16 | 0 | **FAIL** |

## Sample-by-Sample Details

### `test_step3_constant_positive` — PASS

| Index `n` | Input `x[n]` | Expected `y[n]` | Actual `y[n]` | Match |
| :---: | :---: | :---: | :---: | :---: |
| 0 | 25 | 0 | 0 | PASS |
| 1 | 25 | 0 | 0 | PASS |
| 2 | 25 | 25 | 25 | PASS |
| 3 | 25 | 50 | 50 | PASS |
| 4 | 25 | 100 | 100 | PASS |
| 5 | 25 | 150 | 150 | PASS |
| 6 | 25 | 225 | 225 | PASS |
| 7 | 25 | 275 | 275 | PASS |
| 8 | 25 | 300 | 300 | PASS |
| 9 | 25 | 275 | 275 | PASS |
| 10 | 25 | 225 | 225 | PASS |
| 11 | 25 | 150 | 150 | PASS |
| 12 | 25 | 75 | 75 | PASS |
| 13 | 25 | 50 | 50 | PASS |
| 14 | 25 | 75 | 75 | PASS |
| 15 | 25 | 175 | 175 | PASS |

### `test_step3_constant_negative` — PASS

| Index `n` | Input `x[n]` | Expected `y[n]` | Actual `y[n]` | Match |
| :---: | :---: | :---: | :---: | :---: |
| 0 | -25 | 0 | 0 | PASS |
| 1 | -25 | 0 | 0 | PASS |
| 2 | -25 | -25 | -25 | PASS |
| 3 | -25 | -50 | -50 | PASS |
| 4 | -25 | -100 | -100 | PASS |
| 5 | -25 | -150 | -150 | PASS |
| 6 | -25 | -225 | -225 | PASS |
| 7 | -25 | -275 | -275 | PASS |
| 8 | -25 | -300 | -300 | PASS |
| 9 | -25 | -275 | -275 | PASS |
| 10 | -25 | -225 | -225 | PASS |
| 11 | -25 | -150 | -150 | PASS |
| 12 | -25 | -75 | -75 | PASS |
| 13 | -25 | -50 | -50 | PASS |
| 14 | -25 | -75 | -75 | PASS |
| 15 | -25 | -175 | -175 | PASS |

### `test_step3_impulse` — PASS

| Index `n` | Input `x[n]` | Expected `y[n]` | Actual `y[n]` | Match |
| :---: | :---: | :---: | :---: | :---: |
| 0 | 1 | 0 | 0 | PASS |
| 1 | 0 | 0 | 0 | PASS |
| 2 | 0 | 1 | 1 | PASS |
| 3 | 0 | 1 | 1 | PASS |
| 4 | 0 | 2 | 2 | PASS |
| 5 | 0 | 2 | 2 | PASS |
| 6 | 0 | 3 | 3 | PASS |
| 7 | 0 | 2 | 2 | PASS |
| 8 | 0 | 1 | 1 | PASS |
| 9 | 0 | -1 | -1 | PASS |
| 10 | 0 | -2 | -2 | PASS |
| 11 | 0 | -3 | -3 | PASS |
| 12 | 0 | -3 | -3 | PASS |
| 13 | 0 | -1 | -1 | PASS |
| 14 | 0 | 1 | 1 | PASS |
| 15 | 0 | 4 | 4 | PASS |

### `test_step3_positive_and_negative` — PASS

| Index `n` | Input `x[n]` | Expected `y[n]` | Actual `y[n]` | Match |
| :---: | :---: | :---: | :---: | :---: |
| 0 | 12 | 0 | 0 | PASS |
| 1 | -8 | 0 | 0 | PASS |
| 2 | 25 | 12 | 12 | PASS |
| 3 | -17 | 4 | 4 | PASS |
| 4 | 40 | 41 | 41 | PASS |
| 5 | -33 | 16 | 16 | PASS |
| 6 | 5 | 93 | 93 | PASS |
| 7 | -50 | 23 | 23 | PASS |
| 8 | 18 | 89 | 89 | PASS |
| 9 | -9 | -52 | -52 | PASS |
| 10 | 31 | 7 | 7 | PASS |
| 11 | -22 | -162 | -162 | PASS |
| 12 | 14 | -98 | -98 | PASS |
| 13 | -6 | -215 | -215 | PASS |
| 14 | 27 | -56 | -56 | PASS |
| 15 | -11 | -8 | -8 | PASS |

### `test_step3_overflow_wraparound` — PASS

| Index `n` | Input `x[n]` | Expected `y[n]` | Actual `y[n]` | Match |
| :---: | :---: | :---: | :---: | :---: |
| 0 | 32767 | 0 | 0 | PASS |
| 1 | -32768 | 0 | 0 | PASS |
| 2 | 30000 | 32767 | 32767 | PASS |
| 3 | -30000 | -1 | -1 | PASS |
| 4 | 25000 | -2770 | -2770 | PASS |
| 5 | -25000 | -2 | -2 | PASS |
| 6 | 16384 | 22229 | 22229 | PASS |
| 7 | -16384 | 32766 | 32766 | PASS |
| 8 | 32767 | -26921 | -26921 | PASS |
| 9 | 32767 | -29999 | -29999 | PASS |
| 10 | -32768 | 11385 | 11385 | PASS |
| 11 | -32768 | 13305 | 13305 | PASS |
| 12 | 12345 | 26920 | 26920 | PASS |
| 13 | -23456 | -30851 | -30851 | PASS |
| 14 | 31000 | -29045 | -29045 | PASS |
| 15 | -31000 | -8888 | -8888 | PASS |

### `test_step3_random_seeded` — PASS

| Index `n` | Input `x[n]` | Expected `y[n]` | Actual `y[n]` | Match |
| :---: | :---: | :---: | :---: | :---: |
| 0 | 22615 | 0 | 0 | PASS |
| 1 | -1283 | 0 | 0 | PASS |
| 2 | -1818 | 22615 | 22615 | PASS |
| 3 | -14192 | 21332 | 21332 | PASS |
| 4 | -6449 | -23407 | -23407 | PASS |
| 5 | -1137 | 26654 | 26654 | PASS |
| 6 | 11080 | -24534 | -24534 | PASS |
| 7 | 21215 | 1775 | 1775 | PASS |
| 8 | 3609 | -16744 | -16744 | PASS |
| 9 | -29968 | 12549 | 12549 | PASS |
| 10 | 24300 | 16750 | 16750 | PASS |
| 11 | -24819 | 9805 | 9805 | PASS |
| 12 | 24537 | 22329 | 22329 | PASS |
| 13 | 6748 | -12584 | -12584 | PASS |
| 14 | 9728 | 7610 | 7610 | PASS |
| 15 | 7629 | -18184 | -18184 | PASS |

### `test_step3_back_to_back_no_reset` — FAIL

| Index `n` | Input `x[n]` | Expected `y[n]` | Actual `y[n]` | Match |
| :---: | :---: | :---: | :---: | :---: |
| 0 | 1 | 0 | 700 | FAIL |
| 1 | 1 | 0 | 700 | FAIL |
| 2 | 1 | 1 | 601 | FAIL |
| 3 | 1 | 2 | 502 | FAIL |
| 4 | 1 | 4 | 304 | FAIL |
| 5 | 1 | 6 | 106 | FAIL |
| 6 | 1 | 9 | -191 | FAIL |
| 7 | 1 | 11 | -389 | FAIL |
| 8 | 1 | 12 | -488 | FAIL |
| 9 | 1 | 11 | -389 | FAIL |
| 10 | 1 | 9 | -191 | FAIL |
| 11 | 1 | 6 | 106 | FAIL |
| 12 | 1 | 3 | 403 | FAIL |
| 13 | 1 | 2 | 502 | FAIL |
| 14 | 1 | 3 | 403 | FAIL |
| 15 | 1 | 7 | 7 | PASS |

### `test_step3_tap_cycle_latency` — FAIL

| Index `n` | Input `x[n]` | Expected `cycles` | Actual `cycles` | Match |
| :---: | :---: | :---: | :---: | :---: |
| 0 | 1 | 17 | 16 | FAIL |
| 1 | 1 | 17 | 15 | FAIL |
| 2 | 1 | 17 | 15 | FAIL |
| 3 | 1 | 17 | 15 | FAIL |
| 4 | 1 | 17 | 15 | FAIL |
| 5 | 1 | 17 | 15 | FAIL |
| 6 | 1 | 17 | 15 | FAIL |
| 7 | 1 | 17 | 15 | FAIL |
| 8 | 1 | 17 | 15 | FAIL |
| 9 | 1 | 17 | 15 | FAIL |
| 10 | 1 | 17 | 15 | FAIL |
| 11 | 1 | 17 | 15 | FAIL |
| 12 | 1 | 17 | 15 | FAIL |
| 13 | 1 | 17 | 15 | FAIL |
| 14 | 1 | 17 | 15 | FAIL |
| 15 | 1 | 17 | 15 | FAIL |
