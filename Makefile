SIM ?= verilator
TOPLEVEL_LANG ?= verilog

VERILOG_SOURCES += $(wildcard $(PWD)/hardware/*.sv)
COMPILE_ARGS += -Wno-IMPLICIT -Wno-LATCH

ifeq ($(TRACE),1)
SIM_BUILD    = sim_build_trace
COMPILE_ARGS += --trace --trace-structs
SIM_ARGS     += --trace --trace-file $(PWD)/results/fir_waveform.vcd
endif

COCOTB_TOPLEVEL = FIRFilter
COCOTB_TEST_MODULES = test_fir
COCOTB_HDL_TIMEUNIT = 1ns
COCOTB_HDL_TIMEPRECISION = 1ns

export PYTHONPATH := $(PWD)/src:$(PYTHONPATH)

include $(shell python3 -m cocotb_tools.config --makefiles)/Makefile.sim
