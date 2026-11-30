#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# MISFIT-36: assembles the tile (with the calibration seats and their phase lines), reads its GDS back in a fresh Magic session for DRC and extraction, compares the extraction with
# netgen against core netlist + standard cells + the two macros' references + top_ref.v, and checks supply continuity through
# metal (masa.py) on two flat extractions, one of them with every substrate contact erased.
# Usage: SKY130A=<path> TTDEF=<tt_block_1x2_pg.def> ./lvs.sh <core final dir> <reader2c_macro build dir> <build dir> [variant] [rows]
set -e
HERE=$(cd "$(dirname "$0")" && pwd); F=$(cd "$1" && pwd); M=$(cd "$2" && pwd); mkdir -p "$3"; B=$(cd "$3" && pwd); V=${4:-ok}; ROWS=${5:-36}; EC=$HERE/../..
: "${SKY130A:?}" "${TTDEF:?}"
cp "$F/gds/misfit36_core.gds" "$F/lef/misfit36_core.lef" "$F/pnl/misfit36_core.pnl.v" "$B/"
cp "$M/reader2c_macro.gds" "$M/reader2c_macro.lef" "$M/reader2_slot.pnl.v" "$M/reader2fe_ref.spice" "$M/xc20w_ref.spice" "$M/r2cal_ref.spice" "$B/"
cp "$M/top_ref.v" "$B/unit_ref.v"; cp "$M/macro_ref.v" "$B/macro_ref.v"; cp "$HERE/top_ref.v" "$B/top_ref.v"; cp "$EC/cells/xc19_slot_w/xc19_slot_w.gds" "$B/"
cat "$EC/cells/xc19_slot_core/ref.spice" > "$B/ref.spice"; grep -v "^.include" "$EC/cells/xc19_slot_w/ref_w.spice" >> "$B/ref.spice"
(cd "$HERE" && python3 gen_assemble.py "$TTDEF" "$B/misfit36_core.lef" "$B/reader2c_macro.lef" "$B/assemble.tcl" "$V" "$ROWS") > "$B/assemble.txt"
docker run --rm -v "$B":/work -v "$SKY130A":/pdk:ro hpretl/iic-osic-tools:2025.07 --skip bash -c '
  cd /work; T=tt_um_misfit36; RC=/pdk/libs.tech/magic/sky130A.magicrc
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
readnet spice ref.spice \$c2
readnet spice reader2fe_ref.spice \$c2
readnet spice xc20w_ref.spice \$c2
readnet spice r2cal_ref.spice \$c2
readnet verilog reader2_slot.pnl.v \$c2
readnet verilog unit_ref.v \$c2
readnet verilog macro_ref.v \$c2
readnet verilog misfit36_core.pnl.v \$c2
readnet verilog top_ref.v \$c2
lvs "\$c1 $T" "\$c2 $T" /pdk/libs.tech/netgen/sky130A_setup.tcl lvs.rpt -blackbox
TCL
  netgen -batch source lvs.tcl > netgen.txt 2>&1
  for k in con sin; do
    { echo "drc off"; echo "gds read $T.gds"; echo "load $T"; echo "select top cell"; echo "flatten plano_$k"; echo "load plano_$k"; echo "select top cell"
      [ $k = sin ] && echo "erase psubdiffcont"
      echo "extract all"; echo "ext2spice lvs"; echo "ext2spice -o plano_$k.spice"; echo "quit -noprompt"; } > plano_$k.tcl
    rm -rf plano_$k; mkdir -p plano_$k && cd plano_$k && cp ../$T.gds ../plano_$k.tcl . && magic -dnull -noconsole -rcfile $RC plano_$k.tcl > ../plano_$k.txt 2>&1 && cp plano_$k.spice ..; cd ..
  done' 2>&1 | grep -v "^\[INFO\]" || true
MASA=$(python3 "$HERE/../misfit34/masa.py" "$B/plano_con.spice" "$B/plano_sin.spice" 2>&1 | tail -1)
echo "$V: $(grep "^DRC-GDS" "$B/extract.txt") | $(grep -h "Final result" "$B/lvs.rpt" | tail -1) | property errors: $(grep -c "property errors" "$B/lvs.rpt") | masa: $MASA"
