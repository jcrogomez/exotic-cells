#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# MISFIT-36: cocotb (Icarus) in the hpretl/iic-osic-tools:2025.07 image. Three runs:
#   A  the 13 tests of instrument/test (same file) plus the seat register's, on test top A                     -> a.txt
#   B  reader 2 on slot 1 and the seat lines (MISFIT-33's file, unchanged) plus the calibrator, on the block    -> b.txt
#   M  run B with the mutant (-DMUT36): must fail                                                                -> m.txt
# The phase generators are library cells: B needs the PDK's functional models. Usage: SKY130A=<path> ./run.sh
set -e
HERE=$(cd "$(dirname "$0")" && pwd); : "${SKY130A:?}"
cmp "$HERE/test_misfit.py" "$HERE/../../test/test_misfit.py"; cmp "$HERE/test_reader2.py" "$HERE/../../misfit33/test/test_reader2.py"; cmp "$HERE/test_seat.py" "$HERE/../../misfit33/test/test_seat.py"
docker run --rm -v "$HERE/../..":/work -v "$SKY130A":/pdk:ro hpretl/iic-osic-tools:2025.07 --skip bash -c '
  cd /work/misfit36/test; MK=$(cocotb-config --makefiles)/Makefile.sim; S="SIM=icarus TOPLEVEL_LANG=verilog COCOTB_HDL_TIMEUNIT=1ns COCOTB_HDL_TIMEPRECISION=1ps"
  rm -rf sim_build results.xml; make -f $MK $S TOPLEVEL=tt_um_misfit MODULE=test_misfit,test_seat VERILOG_SOURCES="/work/models/misfit_cell_slot.v /work/misfit36/misfit_core.v /work/misfit36/test/tt_um_misfit.v" > a.txt 2>&1 || true
  B="/pdk/libs.ref/sky130_fd_sc_hd/verilog/primitives.v /pdk/libs.ref/sky130_fd_sc_hd/verilog/sky130_fd_sc_hd.v /work/misfit36/misfit_core.v /work/misfit36/e7_decoder.v /work/misfit36/phasegen.v /work/misfit36/misfit36_core.v /work/reader2/reader2_slot.v /work/reader2/reader2_loop_model.v /work/misfit36/test/tb_misfit36.v"
  rm -rf sim_build results.xml; make -f $MK $S TOPLEVEL=tb_misfit36 MODULE=test_reader2,test_cal VERILOG_SOURCES="$B" COMPILE_ARGS="-DFUNCTIONAL -DUNIT_DELAY=#1" > b.txt 2>&1 || true
  rm -rf sim_build results.xml; make -f $MK $S TOPLEVEL=tb_misfit36 MODULE=test_reader2,test_cal VERILOG_SOURCES="$B" COMPILE_ARGS="-DFUNCTIONAL -DUNIT_DELAY=#1 -DMUT36" > m.txt 2>&1 || true
  rm -rf sim_build results.xml __pycache__' 2>&1 | grep -v "^\[INFO\]" || true
for f in a b m; do echo "$f: $(grep -o "TESTS=[0-9]* PASS=[0-9]* FAIL=[0-9]* SKIP=[0-9]*" "$HERE/$f.txt" | tail -1)"; done
