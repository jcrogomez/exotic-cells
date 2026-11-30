#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# Assembles reader2c_macro (reader2_macro's parts + the calibration seats r2cal), reads its GDS back in a fresh Magic session for DRC
# and extraction, compares with netgen against the same references as lvs.sh plus r2cal's and top_ref_cal.v, and checks ground
# continuity through metal with instrument/misfit34/masa.py on two flat extractions (one with every substrate contact erased).
# Usage: SKY130A=<path> ./lvs_cal.sh <build dir of lvs.sh (reader2_macro)> <r2cal dir> <build dir> [variant]
set -e
HERE=$(cd "$(dirname "$0")" && pwd); M=$(cd "$1" && pwd); C=$(cd "$2" && pwd); mkdir -p "$3"; B=$(cd "$3" && pwd); V=${4:-ok}
: "${SKY130A:?}"
cp "$M/reader2_slot.lef" "$M/reader2_slot.pnl.v" "$M/reader2_unit.gds" "$M/xc20w.gds" "$M/xc20w_ref.spice" "$M/xc20w.tcl" "$M/reader2fe_ref.spice" "$M/top_ref.v" "$B/"
cp "$C/r2cal.gds" "$C/r2cal.tcl" "$C/r2cal_ref.spice" "$B/"; cp "$HERE/top_ref_cal.v" "$B/macro_ref.v"
(cd "$HERE" && python3 gen_macro_cal.py "$B/reader2_slot.lef" "$B/xc20w.tcl" "$B/r2cal.tcl" "$B/assemble.tcl" "$V") > "$B/assemble.txt"
docker run --rm -v "$B":/work -v "$SKY130A":/pdk:ro hpretl/iic-osic-tools:2025.07 --skip bash -c '
  cd /work; T=reader2c_macro; RC=/pdk/libs.tech/magic/sky130A.magicrc
  magic -dnull -noconsole -rcfile $RC assemble.tcl > magic.txt 2>&1
  cat > extract.tcl <<TCL
drc off
gds read $T.gds
load $T
select top cell
drc style drc(full)
drc on ; drc check ; drc catchup
set n 0
foreach {msg boxes} [drc listall why] { incr n ; puts "   \$msg  @ [lrange \$boxes 0 1]" }
puts "DRC-GDS $T violations=\$n"
drc off
extract all
ext2spice lvs
ext2spice -o $T.lvs.spice
quit -noprompt
TCL
  rm -rf ext; mkdir -p ext && cd ext && cp ../$T.gds ../extract.tcl . && magic -dnull -noconsole -rcfile $RC extract.tcl > ../extract.txt 2>&1 && cp $T.lvs.spice ..; cd ..
  cat > lvs.tcl <<TCL
set c1 [readnet spice $T.lvs.spice]
set c2 [readnet verilog /dev/null]
foreach f [glob /pdk/libs.ref/sky130_fd_sc_hd/spice/*.spice] { readnet spice \$f \$c2 }
readnet spice reader2fe_ref.spice \$c2
readnet spice xc20w_ref.spice \$c2
readnet spice r2cal_ref.spice \$c2
readnet verilog reader2_slot.pnl.v \$c2
readnet verilog top_ref.v \$c2
readnet verilog macro_ref.v \$c2
lvs "\$c1 $T" "\$c2 $T" /pdk/libs.tech/netgen/sky130A_setup.tcl lvs.rpt -blackbox
TCL
  netgen -batch source lvs.tcl > netgen.txt 2>&1
  for k in con sin; do
    { echo "drc off"; echo "gds read $T.gds"; echo "load $T"; echo "select top cell"; echo "flatten plano_$k"; echo "load plano_$k"; echo "select top cell"
      [ $k = sin ] && echo "erase psubdiffcont"
      echo "extract all"; echo "ext2spice lvs"; echo "ext2spice -o plano_$k.spice"
      [ $k = con ] && { echo "ext2spice cthresh 0"; echo "ext2spice rthresh infinite"; echo "ext2spice -o r2cflat.pex.spice"; }
      echo "quit -noprompt"; } > plano_$k.tcl
    rm -rf plano_$k; mkdir -p plano_$k && cd plano_$k && cp ../$T.gds ../plano_$k.tcl . && magic -dnull -noconsole -rcfile $RC plano_$k.tcl > ../plano_$k.txt 2>&1 && cp *.spice ..; cd ..
  done' 2>&1 | grep -v "^\[INFO\]" || true
MASA=$(python3 "$HERE/../../misfit34/masa.py" "$B/plano_con.spice" "$B/plano_sin.spice" 2>&1 | tail -1)
echo "$V: $(grep "^DRC-GDS" "$B/extract.txt") | $(grep -h "Final result" "$B/lvs.rpt" | tail -1) | property errors: $(grep -c "property errors" "$B/lvs.rpt") | masa: $MASA"
