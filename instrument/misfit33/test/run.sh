#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# MISFIT-33: cocotb (Icarus) in the hpretl/iic-osic-tools:2025.07 image. Three runs:
#   A  the 13 tests of instrument/test (same file) plus the seat register, on test top A      -> a.txt
#   B  reader 2 on slot 1 and the seat lines, on the block's own RTL                          -> b.txt
#   M  run B with the mutant (-DMUT33): must fail                                             -> m.txt
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
cmp "$HERE/test_misfit.py" "$HERE/../../test/test_misfit.py"
docker run --rm -v "$HERE/../..":/work hpretl/iic-osic-tools:2025.07 --skip bash -c '
  cd /work/misfit33/test; MK=$(cocotb-config --makefiles)/Makefile.sim; S="SIM=icarus TOPLEVEL_LANG=verilog COCOTB_HDL_TIMEUNIT=1ns COCOTB_HDL_TIMEPRECISION=1ps"
  rm -rf sim_build results.xml; make -f $MK $S TOPLEVEL=tt_um_misfit MODULE=test_misfit,test_seat VERILOG_SOURCES="/work/models/misfit_cell_slot.v /work/misfit33/misfit_core.v /work/misfit33/test/tt_um_misfit.v" > a.txt 2>&1 || true
  B="/work/misfit33/misfit_core.v /work/misfit33/e7_decoder.v /work/misfit33/misfit33_core.v /work/reader2/reader2_slot.v /work/reader2/reader2_loop_model.v /work/misfit33/test/tb_misfit33.v"
  rm -rf sim_build results.xml; make -f $MK $S TOPLEVEL=tb_misfit33 MODULE=test_reader2 VERILOG_SOURCES="$B" > b.txt 2>&1 || true
  rm -rf sim_build results.xml; make -f $MK $S TOPLEVEL=tb_misfit33 MODULE=test_reader2 VERILOG_SOURCES="$B" COMPILE_ARGS=-DMUT33 > m.txt 2>&1 || true
  rm -rf sim_build results.xml __pycache__' 2>&1 | grep -v "^\[INFO\]" || true
for f in a b m; do echo "$f: $(grep -o "TESTS=[0-9]* PASS=[0-9]* FAIL=[0-9]* SKIP=[0-9]*" "$HERE/$f.txt" | tail -1)"; done
