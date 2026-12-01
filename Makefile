SIM ?= verilator
TOPLEVEL_LANG ?= verilog

VERILOG_SOURCES += $(wildcard $(PWD)/hardware/*.sv)
EXTRA_ARGS += -Wno-IMPLICIT -Wno-LATCH

COCOTB_TOPLEVEL = FIRFilter
COCOTB_TEST_MODULES = test_fir
COCOTB_HDL_TIMEUNIT = 1ns
COCOTB_HDL_TIMEPRECISION = 1ns

export PYTHONPATH := $(PWD)/src:$(PYTHONPATH)

include $(shell python3 -m cocotb_tools.config --makefiles)/Makefile.sim