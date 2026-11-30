#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# MISFIT-36: cocotb (Icarus) on the gate netlist of the placed core with the calibrator, with the PDK's functional cell models and unit delay.
#   G  test_reader2.py (MISFIT-33), test_gl.py (MISFIT-35) and test_cal.py, all unchanged   -> gl.txt
#   (no mutant here: a netlist cannot take the RTL mutant; MISFIT-35 showed this harness sees a swapped line)
# Usage: SKY130A=<path> ./run_gl.sh <gate netlist .nl.v>
set -e
HERE=$(cd "$(dirname "$0")" && pwd); NL=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); : "${SKY130A:?}"
docker run --rm -v "$HERE/..":/work -v "$NL":/nl.v:ro -v "$SKY130A":/pdk:ro hpretl/iic-osic-tools:2025.07 --skip bash -c '
  cd /work/misfit36; MK=$(cocotb-config --makefiles)/Makefile.sim; export PYTHONPATH=/work/misfit36/test:/work/misfit35
  S="SIM=icarus TOPLEVEL_LANG=verilog COCOTB_HDL_TIMEUNIT=1ns COCOTB_HDL_TIMEPRECISION=1ps TOPLEVEL=tb_misfit36 MODULE=test_reader2,test_gl,test_cal"
  V="/pdk/libs.ref/sky130_fd_sc_hd/verilog/primitives.v /pdk/libs.ref/sky130_fd_sc_hd/verilog/sky130_fd_sc_hd.v /nl.v /work/reader2/reader2_slot.v /work/reader2/reader2_loop_model.v /work/misfit36/test/tb_misfit36.v"
  rm -rf sim_build results.xml; make -f $MK $S VERILOG_SOURCES="$V" COMPILE_ARGS="-DFUNCTIONAL -DUNIT_DELAY=#1 -DSIM" > gl.txt 2>&1 || true
  rm -rf sim_build results.xml __pycache__' 2>&1 | grep -v "^\[INFO\]" || true
for f in gl; do echo "$f: $(grep -o "TESTS=[0-9]* PASS=[0-9]* FAIL=[0-9]* SKIP=[0-9]*" "$HERE/$f.txt" | tail -1)"; done
