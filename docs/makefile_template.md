# Cocotb + Verilator Makefile Template (Verilog & SystemVerilog)

```makefile
# ==============================================================================
# Cocotb 2.0+ Makefile Template for Verilator (Verilog / SystemVerilog)
# ==============================================================================

# --- 1. Simulator & Language --------------------------------------------------
SIM ?= verilator
# Always keep TOPLEVEL_LANG=verilog for both Verilog (.v) and SystemVerilog (.sv).
# Verilator automatically compiles .sv files as SystemVerilog.
TOPLEVEL_LANG ?= verilog

# --- 2. RTL Sources & Include Directories -------------------------------------
# Add all .v / .sv files (or use wildcard for a single directory)
VERILOG_SOURCES += $(wildcard $(PWD)/hardware/*.sv)
# VERILOG_SOURCES += $(PWD)/hardware/other.v

# Optional: header / `include search paths (`+incdir+<dir>` in Verilator)
# VERILOG_INCLUDE_DIRS += $(PWD)/hardware/include

# --- 3. Top-Level Module & Python Test Modules --------------------------------
COCOTB_TOPLEVEL     = TopModuleName
# Comma-separated Python module names (without .py) containing @cocotb.test()
COCOTB_TEST_MODULES = test_main

# Add Python source folder(s) to PYTHONPATH so Cocotb can import your modules
export PYTHONPATH := $(PWD)/src:$(PYTHONPATH)

# --- 4. Simulation Time Unit & Precision --------------------------------------
COCOTB_HDL_TIMEUNIT      = 1ns
COCOTB_HDL_TIMEPRECISION = 1ns

# --- 5. Verilator Compile & Build Options -------------------------------------
# Flags passed ONLY to Verilator during RTL -> C++ translation:
#   --sv                  : force SystemVerilog parsing even for .v files
#   -Wall                 : enable all lint warnings
#   -Wno-<RULE>           : suppress specific warnings (e.g. -Wno-LATCH -Wno-IMPLICIT)
#   --assert              : enable SystemVerilog assertions (SVA / assert)
#   -G<PARAM>=<VALUE>     : override top-level Verilog parameter
#   -D<MACRO>=<VALUE>     : define Verilog preprocessor macro
#   --coverage            : enable line/toggle/functional HDL coverage
#   --trace --trace-structs       : enable VCD waveform dumping
#   --trace-fst --trace-structs   : enable compressed FST waveform dumping (smaller/faster)
COMPILE_ARGS += -Wall
# COMPILE_ARGS += --trace --trace-structs
# COMPILE_ARGS += --trace-fst
# SIM_ARGS += --trace

# COMPILE_ARGS += --assert
# COMPILE_ARGS += -GWIDTH=16 -DSIMULATION=1

# Flags passed to GNU Make when compiling generated C++ in sim_build/
# BUILD_ARGS += -j$(nproc)

# --- 6. Simulation Runtime Arguments ------------------------------------------
# Flags passed ONLY at simulation execution time:
#   --trace               : actually write dump.vcd (when compiled with --trace)
#   --trace-file out.vcd  : custom waveform output file path
# SIM_ARGS += --trace

# Flags passed to BOTH Verilator compile phase AND simulation execution phase
# (e.g., warning suppressions or Verilator runtime flags)
# EXTRA_ARGS += -Wno-IMPLICIT -Wno-LATCH

# Verilog +plusargs passed to the simulation executable
# COCOTB_PLUSARGS += +VERBOSE=1

# --- 7. Build Directory & Custom Dependencies ---------------------------------
# SIM_BUILD ?= sim_build
# CUSTOM_COMPILE_DEPS += $(PWD)/hardware/include/defs.svh
# CUSTOM_SIM_DEPS     += $(PWD)/data/init.hex

# Optional: custom Verilator installation bin directory
# VERILATOR_BIN_DIR ?= /usr/local/bin

# Optional: prefix/suffix for the simulation command (e.g. gdb, valgrind)
# SIM_CMD_PREFIX ?=
# SIM_CMD_SUFFIX ?=

# --- 8. Cocotb Runtime Controls (Environment Variables) -----------------------
# export COCOTB_TESTCASE       ?= test_name1,test_name2   # Run specific @cocotb.test()
# export COCOTB_TEST_FILTER    ?= .*smoke.*               # Regex filter for test names
# export COCOTB_RANDOM_SEED    ?= 12345                   # Fixed seed for reproducibility
# export COCOTB_LOG_LEVEL      ?= INFO                    # DEBUG | INFO | WARNING | ERROR
# export COCOTB_REDUCED_LOG_FMT ?= 1                      # Shorter log lines
# export COCOTB_RESULTS_FILE   ?= results.xml             # xUnit XML output file
# export COCOTB_RESOLVE_X      ?= VALUE_ERROR             # Handling X/Z on int conversion
# export COCOTB_PDB_ON_EXCEPTION ?= 1                     # Drop into pdb on failure
# export COCOTB_ANSI_OUTPUT    ?= 1                       # Force colored output
# export COCOTB_USER_COVERAGE  ?= 1                       # Python coverage collection
# export COVERAGE_RCFILE       ?= .coveragerc

# --- 9. Include Cocotb Core Simulator Rules -----------------------------------
include $(shell python3 -m cocotb_tools.config --makefiles)/Makefile.sim
```

---

1. **Difference between `COMPILE_ARGS`, `SIM_ARGS`, and `EXTRA_ARGS`:**
   With Verilator and Cocotb, simulation runs in **two completely separate phases**. The difference between these three variables comes directly from those two phases:

   - **Phase 1 — Compile (Translate `.v`/`.sv` to C++ and build `sim_build/Vtop`):**
     `Makefile.verilator` runs:
     ```bash
     verilator -cc --exe -Mdir sim_build --top-module <COCOTB_TOPLEVEL> $(COMPILE_ARGS) $(EXTRA_ARGS) $(VERILOG_SOURCES) ...
     ```
     and then builds the `sim_build/Vtop` executable with `g++`.
     - At this point, **no simulation is running yet**—only the hardware is parsed and compiled.
     - Put anything related to **code analysis, warnings, macros, parameters, or compiling extra instrumentation into C++** in **`COMPILE_ARGS`**:
       - `-Wall`, `-Wno-LATCH`, `-Wno-IMPLICIT` (linting and warning rules)
       - `--sv` (parse `.v` files as SystemVerilog)
       - `-D...` and `-G...` (preprocessor macros and top-level parameters)
       - `--trace` or `--trace-fst` (compile waveform-recording support into `Vtop`)

   - **Phase 2 — Simulate (Run the binary + Cocotb Python tests):**
     Next, the compiled executable is launched:
     ```bash
     ./sim_build/Vtop $(SIM_ARGS) $(EXTRA_ARGS) $(COCOTB_PLUSARGS)
     ```
     - Here, the Python interpreter (`COCOTB_TEST_MODULES`) connects to `Vtop` and advances simulation cycle by cycle.
     - Put anything related to **runtime behavior** in **`SIM_ARGS`**:
       - `--trace` (if compiled with `--trace`, tells `Vtop` to actually write `dump.vcd` during this run)
       - `--trace-file results/wave.vcd` (set a custom waveform output path)

   > **Handy note on `--trace` in Verilator:**
   > `--trace` in `COMPILE_ARGS` means *"build waveform-dumping support into the executable"*, while `--trace` in `SIM_ARGS` means *"actually record the waveform file during this run"*. If you omit the first, the second won't work; if you omit the second, no `.vcd` file is written.

   - **So what is `EXTRA_ARGS`?**
     `EXTRA_ARGS` is a shortcut passed to **both phases** (both `verilator` in Phase 1 and `./sim_build/Vtop` in Phase 2).
     - It is convenient for flags valid in both steps (such as `--trace`).
     - However, keeping compile-only flags (such as `-Wall`, `-G...`, or `-Wno-IMPLICIT -Wno-LATCH`) in `COMPILE_ARGS` and runtime flags in `SIM_ARGS` is cleaner structurally, so each phase receives only the flags meant for it.

2. **Useful CLI Overrides (without editing the `Makefile`):**
   - Run a specific test only:
     ```bash
     make COCOTB_TESTCASE=test_smoke_part1
     ```
   - Run tests matching a regex filter with debug logging:
     ```bash
     make COCOTB_TEST_FILTER=random COCOTB_LOG_LEVEL=DEBUG
     ```
   - Speed up C++ compilation across all CPU cores:
     ```bash
     make BUILD_ARGS="-j$(nproc)"
     ```
   - Launch `gdb` debug session (built-in target in `Makefile.verilator`):
     ```bash
     make debug
     ```
   - Clean `sim_build/` and `results.xml`:
     ```bash
     make clean
     ```
