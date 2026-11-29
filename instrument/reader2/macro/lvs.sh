#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# Assembles reader2_macro (unit + xc20w matrix), reads its GDS back in a fresh Magic session for DRC and extraction, and compares
# with netgen against: the block's powered netlist + standard cells + reader2fe's reference + the unit's top + xc20w's reference + top_ref.v.
# With variant "ok" it also writes the flat extraction with every capacitance (r2mflat.pex.spice, r2mflat.ext) for simulation.
# Usage: SKY130A=<path> ./lvs.sh <LibreLane final dir of the block> <unit build dir> <matrix dir> <build dir> [variant]
set -e
HERE=$(cd "$(dirname "$0")" && pwd); F=$(cd "$1" && pwd); U=$(cd "$2" && pwd); M=$(cd "$3" && pwd); mkdir -p "$4"; B=$(cd "$4" && pwd); V=${5:-ok}
: "${SKY130A:?}"
cp "$F/lef/reader2_slot.lef" "$F/pnl/reader2_slot.pnl.v" "$U/reader2_unit.gds" "$M/xc20w.gds" "$M/xc20w_ref.spice" "$M/xc20w.tcl" "$B/"
cp "$HERE/../../../experiments/misfit22/reader2fe/reader2fe_ref.spice" "$HERE/../unit/top_ref.v" "$B/"; cp "$HERE/top_ref.v" "$B/macro_ref.v"
(cd "$HERE" && python3 gen_macro.py "$B/reader2_slot.lef" "$B/xc20w.tcl" "$B/assemble.tcl" "$V") > "$B/assemble.txt"
docker run --rm -e V="$V" -v "$B":/work -v "$SKY130A":/pdk:ro hpretl/iic-osic-tools:2025.07 --skip bash -c '
  cd /work; T=reader2_macro; RC=/pdk/libs.tech/magic/sky130A.magicrc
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
readnet verilog reader2_slot.pnl.v \$c2
readnet verilog top_ref.v \$c2
readnet verilog macro_ref.v \$c2
lvs "\$c1 $T" "\$c2 $T" /pdk/libs.tech/netgen/sky130A_setup.tcl lvs.rpt -blackbox
TCL
  netgen -batch source lvs.tcl > netgen.txt 2>&1
  if [ "$V" = ok ]; then
    cat > flat.tcl <<TCL
drc off
gds read $T.gds
load $T
select top cell
flatten r2mflat
load r2mflat
select top cell
extract all
ext2spice lvs
ext2spice -o r2mflat.dev.spice
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice -o r2mflat.pex.spice
quit -noprompt
TCL
    rm -rf flat; mkdir -p flat && cd flat && cp ../$T.gds ../flat.tcl . && magic -dnull -noconsole -rcfile $RC flat.tcl > flat.txt 2>&1; cd ..
  fi' 2>&1 | grep -v "^\[INFO\]" || true
echo "$V: $(grep "^DRC-GDS" "$B/extract.txt") | $(grep -h "Final result" "$B/lvs.rpt" | tail -1) | pins: $(grep -ci "pin.*mismatch\|pins do not match\|mismatch.*pin" "$B/lvs.rpt" "$B/netgen.txt" | paste -sd+ - | bc) | property errors: $(grep -c "property errors" "$B/lvs.rpt")"
