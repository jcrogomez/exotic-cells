#!/bin/bash
# MISFIT-35: (1) pruebas sobre el netlist de puertas del nucleo colocado y su mutante; (2) los dos decks de KLayout sobre la unidad
# del lector 2, el macro del lector 2 y la tesela de MISFIT-34. Uso: corre.sh > corre.out
cd "$(dirname "$0")"; H=$PWD; LF=/Users/juancarlosromero/made-in-TaiJuan/projects/ZTASIC/local_flow; I=$H/../../instrument/misfit35
export SKY130A=$LF/pdk_host/ciel/sky130/versions/8afc8346a57fe1ab7934ba5a6056ea8b43078e71/sky130A
echo "inicio $(date '+%Y-%m-%d %H:%M:%S %Z')"
$I/run_gl.sh $H/bloque/misfit33_core.nl.v > gl.txt 2>&1; cat gl.txt
{ $I/klayout.sh $H/../misfit29/macro_p1/reader2_unit.gds reader2_unit $H/kl_unidad
  $I/klayout.sh $H/../misfit29/macro_p1/reader2_macro.gds reader2_macro $H/kl_macro
  $I/klayout.sh $H/../misfit34/tesela/tt_um_misfit34.gds tt_um_misfit34 $H/kl_tesela; } > klayout.txt 2>&1; cat klayout.txt
python3 analiza35.py > m35.txt 2>&1; cat m35.txt
echo "fin $(date '+%Y-%m-%d %H:%M:%S %Z')"
