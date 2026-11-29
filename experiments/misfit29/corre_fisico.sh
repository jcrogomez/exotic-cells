#!/bin/bash
# MISFIT-29, parte fisica: macro (unidad de MISFIT-28 + matriz xc20w de MISFIT-16), DRC + LVS, tres mutantes, extraccion plana.
# Uso: corre_fisico.sh   (no pisa una carpeta macro_p1 que exista)
LF=/Users/juancarlosromero/made-in-TaiJuan/projects/ZTASIC/local_flow; R=/Users/juancarlosromero/made-in-TaiJuan/projects/ZTASIC/06_exotic_cells
PDK=$LF/pdk_host/ciel/sky130/versions/8afc8346a57fe1ab7934ba5a6056ea8b43078e71/sky130A; E=$R/experiments/misfit29; M=$R/instrument/reader2/macro
F=$LF/misfit28_r2_a/runs/core/final; U=$R/experiments/misfit28/unidad_p1; X=$R/experiments/misfit16/xc20w
[ -e "$E/macro_p1" ] && { echo "ya existe macro_p1: no se pisa"; exit 1; }
echo "inicio $(date '+%Y-%m-%d %H:%M:%S %Z')"
SKY130A=$PDK "$M/lvs.sh" $F $U $X "$E/macro_p1" ok | tail -1 > "$E/macro.txt"; cat "$E/macro.txt"
for v in noX noGND selcruz; do SKY130A=$PDK "$M/lvs.sh" $F $U $X "$E/mut_$v" $v | tail -1; done > "$E/mutantes.txt"; cat "$E/mutantes.txt"
echo "extraccion plana: $(grep -c '^X' "$E/macro_p1/flat/r2mflat.pex.spice") dispositivos, $(grep -c '^C' "$E/macro_p1/flat/r2mflat.pex.spice") condensadores"; echo "fin $(date '+%Y-%m-%d %H:%M:%S %Z')"
