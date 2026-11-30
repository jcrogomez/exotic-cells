#!/bin/bash
# MISFIT-36: the core with the calibrator, placed with the pin template of
# misfit36/gen_def.py. Usage: harden.sh <log file> [rows, default 36]  -> local_flow/misfit36_core_r<rows>/runs/core/final. Cap 1500 s (gtimeout).
LF=/Users/juancarlosromero/made-in-TaiJuan/projects/ZTASIC/local_flow; R=/Users/juancarlosromero/made-in-TaiJuan/projects/ZTASIC/06_exotic_cells
I=$R/instrument; TTDEF=$LF/tt-support-tools/tech/sky130A/def/tt_block_1x2_pg.def; export PATH="$LF/venv_tt/bin:$PATH"; T=$(command -v gtimeout || command -v timeout)
ROWS=${2:-36}; d=$LF/misfit36_core_r$ROWS; rm -rf $d; mkdir -p $d/runs/core; cp $I/misfit36/{config.json,core.sdc,e7_decoder.v,misfit_core.v,phasegen.v,misfit36_core.v} $d/
python3 $I/misfit36/gen_def.py $TTDEF $d/core_template.def $ROWS
python3 - $d $ROWS <<'P'
import json,sys
d,rows=sys.argv[1],int(sys.argv[2]); c=json.load(open(d+"/config.json")); c["DIE_AREA"]=f"0 0 161.00 {rows*2.72:.2f}"; c["ROUTING_OBSTRUCTIONS"]=[f"met4 0 0 161 {rows*2.72-7.04:.2f}"]; json.dump(c,open(d+"/config.json","w"),indent=2)
P
echo "empieza $(date '+%Y-%m-%d %H:%M:%S %Z')"
(cd $d && $T 1500 librelane --pdk-root ../pdk_host --docker-no-tty --dockerized --run-tag core --force-run-dir runs/core config.json > "$1" 2>&1); rc=$?
if [ $rc = 124 ]; then for id in $(docker ps -q --filter ancestor=ghcr.io/librelane/librelane:3.0.14); do docker inspect -f '{{.Mounts}}' $id | grep -q "$d" && docker stop $id >/dev/null 2>&1; done; fi
echo "acaba $(date '+%Y-%m-%d %H:%M:%S %Z') rc=$rc"
