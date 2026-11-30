#!/bin/bash
# MISFIT-33: (1) pruebas del RTL (cocotb) y su mutante; (2) colocacion del bloque misfit33_core con plantilla de pines, 32 filas;
# solo si la de 32 filas no cierra limpio, (3) la misma con 36 filas. Tope 1500 s por corrida de flujo (gtimeout). Uso: corre.sh
cd "$(dirname "$0")"; H=$PWD
LF=/Users/juancarlosromero/made-in-TaiJuan/projects/ZTASIC/local_flow; R=/Users/juancarlosromero/made-in-TaiJuan/projects/ZTASIC/06_exotic_cells
I=$R/instrument/misfit33; TTDEF=$LF/tt-support-tools/tech/sky130A/def/tt_block_1x2_pg.def; export PATH="$LF/venv_tt/bin:$PATH"
T=$(command -v gtimeout || command -v timeout)
echo "inicio $(date '+%Y-%m-%d %H:%M:%S %Z')"
sh $I/test/run.sh > pruebas.txt 2>&1; tail -3 pruebas.txt
flujo(){
  rows=$1; d=$LF/misfit33_core_r$rows; rm -rf $d; mkdir -p $d/runs/core; cp $I/{config.json,e7_decoder.v,misfit_core.v,misfit33_core.v} $d/
  python3 $I/gen_def.py $TTDEF $d/core_template.def $rows
  python3 - $d $rows <<'P'
import json,sys
d,rows=sys.argv[1],int(sys.argv[2]); c=json.load(open(d+"/config.json")); c["DIE_AREA"]=f"0 0 161.00 {rows*2.72:.2f}"; c["ROUTING_OBSTRUCTIONS"]=[f"met4 0 0 161 {rows*2.72-7.04:.2f}"]
json.dump(c,open(d+"/config.json","w"),indent=2)
P
  echo "  empieza $rows filas $(date +%H:%M:%S)"
  (cd $d && $T 1500 librelane --pdk-root ../pdk_host --docker-no-tty --dockerized --run-tag core --force-run-dir runs/core config.json > $H/harden_r$rows.log 2>&1); rc=$?
  if [ $rc = 124 ]; then for id in $(docker ps -q --filter ancestor=ghcr.io/librelane/librelane:3.0.14); do docker inspect -f '{{.Mounts}}' $id | grep -q "$d" && docker stop $id >/dev/null 2>&1; done; fi
  echo "  $rows filas $(date +%H:%M:%S) rc=$rc"
}
flujo 32
python3 analiza33.py > m33.txt 2>&1
if ! grep -q "^32 filas: cierra limpio" m33.txt; then flujo 36; python3 analiza33.py > m33.txt 2>&1; fi
cat m33.txt; echo "fin $(date '+%Y-%m-%d %H:%M:%S %Z')"
