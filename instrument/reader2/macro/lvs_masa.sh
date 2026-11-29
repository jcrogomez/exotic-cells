#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# Ground-continuity LVS of reader2_macro. Magic merges every net that touches the substrate, so a cut ground strap still gives
# "match" (MISFIT-04, blind spot S2; MISFIT-29, mutant noGND). Here the substrate contacts of the two custom cells (xc20w, reader2fe)
# are erased from a copy before extracting: their GND then reaches VGND only through metal, and a cut shows up as a mismatch.
# The copy is for this check only (it would not pass DRC).
# Usage: SKY130A=<path> ./lvs_masa.sh <build dir of lvs.sh, variant ok> <out dir> [cut]     cut: none (default), matriz, fe
set -e
HERE=$(cd "$(dirname "$0")" && pwd); B=$(cd "$1" && pwd); mkdir -p "$2"; O=$(cd "$2" && pwd); C=${3:-none}
: "${SKY130A:?}"
cp "$B/reader2_macro.gds" "$B/reader2_slot.pnl.v" "$B/reader2fe_ref.spice" "$B/xc20w_ref.spice" "$B/top_ref.v" "$B/macro_ref.v" "$B/assemble.txt" "$O/"
# via3 of each ground stack: matrix in macro coordinates, front end in unit coordinates (from assemble.txt and plano.py)
MXY=$(sed -n 's/.*GND stack at (\([0-9.]*\), \([0-9.]*\)).*/\1 \2/p' "$O/assemble.txt")
FXY=$(cd "$HERE/../unit" && python3 -c "import plano as P; print(${MXY% *}, P.FEO[1] + (P.FE['GND'][1] + P.FE['GND'][3]) / 2)")
docker run --rm -e C="$C" -e MXY="$MXY" -e FXY="$FXY" -v "$O":/work -v "$SKY130A":/pdk:ro hpretl/iic-osic-tools:2025.07 --skip bash -c '
  cd /work; T=reader2_macro; RC=/pdk/libs.tech/magic/sky130A.magicrc
  cutbox() { echo "box [expr $1 - 0.3]um [expr $2 - 0.3]um [expr $1 + 0.3]um [expr $2 + 0.3]um ; erase via3"; }
  { echo "drc off"; echo "gds read $T.gds"
    for c in xc20w reader2fe; do echo "load $c ; select top cell ; erase psubdiffcont"; done
    [ "$C" = matriz ] && { echo "load $T"; cutbox $MXY; }
    [ "$C" = fe ] && { echo "load reader2_unit"; cutbox $FXY; }
    echo "load $T ; select top cell ; extract all ; ext2spice lvs ; ext2spice -o $T.masa.spice ; quit -noprompt"; } > masa.tcl
  rm -rf ext; mkdir -p ext && cd ext && cp ../$T.gds ../masa.tcl . && magic -dnull -noconsole -rcfile $RC masa.tcl > ../masa.txt 2>&1 && cp $T.masa.spice ..; cd ..
  cat > lvs.tcl <<TCL
set c1 [readnet spice $T.masa.spice]
set c2 [readnet verilog /dev/null]
foreach f [glob /pdk/libs.ref/sky130_fd_sc_hd/spice/*.spice] { readnet spice \$f \$c2 }
readnet spice reader2fe_ref.spice \$c2
readnet spice xc20w_ref.spice \$c2
readnet verilog reader2_slot.pnl.v \$c2
readnet verilog top_ref.v \$c2
readnet verilog macro_ref.v \$c2
lvs "\$c1 $T" "\$c2 $T" /pdk/libs.tech/netgen/sky130A_setup.tcl lvs.rpt -blackbox
TCL
  netgen -batch source lvs.tcl > netgen.txt 2>&1' 2>&1 | grep -v "^\[INFO\]" || true
echo "masa, corte $C: $(grep -h "Final result" "$O/lvs.rpt" | tail -1)"
