# Simulate the full adder in both HDLs.
#   make sim       run both testbenches
#   make verilog   Icarus Verilog  -> build/full_adder.vcd
#   make vhdl      GHDL            -> build/full_adder.ghw
#   make wave      open the Verilog waveform (WAVE=vhdl for the VHDL one)
#   make pictures  simulate, then draw both waveforms as SVG images in build/
#   make clean

BUILD := build

# bash for `set -o pipefail` in the Docker recipe (macOS make 3.81 ignores .SHELLFLAGS).
SHELL := /bin/bash

# GHDL: use a native install if present, otherwise the official Docker image.
# Docker Desktop can't mount /Library by default, so the sources are streamed
# into the container with tar and the waveform is streamed back the same way.
GHDL_IMAGE  ?= ghdl/ghdl:6.1.0-llvm-ubuntu-24.04
NATIVE_GHDL := $(shell command -v ghdl 2>/dev/null)
GHDL_FLAGS := --std=08 --workdir=$(BUILD)

VIEWER ?= $(shell command -v surfer 2>/dev/null || command -v gtkwave 2>/dev/null)
WAVE   ?= verilog

.PHONY: sim verilog vhdl wave pictures clean

sim: verilog vhdl

$(BUILD):
	mkdir -p $(BUILD)

verilog: | $(BUILD)
	iverilog -g2012 -Wall -o $(BUILD)/full_adder_tb.vvp verilog/full_adder.v verilog/full_adder_tb.v
	cd $(BUILD) && vvp -n full_adder_tb.vvp

GHDL_SCRIPT := ghdl -a $(GHDL_FLAGS) vhdl/full_adder.vhd vhdl/full_adder_tb.vhd \
  && ghdl -e $(GHDL_FLAGS) full_adder_tb \
  && ghdl -r $(GHDL_FLAGS) full_adder_tb --wave=$(BUILD)/full_adder.ghw --vcd=$(BUILD)/full_adder_vhdl.vcd --assert-level=error

vhdl: | $(BUILD)
ifneq ($(NATIVE_GHDL),)
	$(GHDL_SCRIPT)
else
	set -o pipefail; tar cf - vhdl | docker run --rm -i --platform linux/amd64 $(GHDL_IMAGE) \
	  sh -c 'mkdir -p /work/$(BUILD) && cd /work && tar xf - && { $(GHDL_SCRIPT); } >&2 && tar cf - $(BUILD)/full_adder.ghw $(BUILD)/full_adder_vhdl.vcd' \
	  | tar xf -
endif

# With Surfer, full_adder.surfer pre-adds every signal and zooms to fit.
VIEWER_ARGS = $(if $(findstring surfer,$(VIEWER)),-c full_adder.surfer)

wave:
	@test -n "$(VIEWER)" || { echo "No waveform viewer found: brew install surfer"; exit 1; }
ifeq ($(WAVE),vhdl)
	$(VIEWER) $(VIEWER_ARGS) $(BUILD)/full_adder.ghw
else
	$(VIEWER) $(VIEWER_ARGS) $(BUILD)/full_adder.vcd
endif

pictures: sim
	python3 wave_to_svg.py $(BUILD)/full_adder.vcd      $(BUILD)/waveform_verilog.svg "Verilog (Icarus)"
	python3 wave_to_svg.py $(BUILD)/full_adder_vhdl.vcd $(BUILD)/waveform_vhdl.svg    "VHDL (GHDL)"

clean:
	rm -rf $(BUILD) *.cf *.o
