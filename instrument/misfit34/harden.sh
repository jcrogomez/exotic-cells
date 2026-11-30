#!/bin/bash
# MISFIT-34: the MISFIT-33 core (same three Verilog files, same configuration, 36 rows) placed again with the pin template of
# misfit34/gen_def.py. Usage: harden.sh <log file>      -> local_flow/misfit34_core/runs/core/final. Cap 1500 s (gtimeout).
LF=/Users/juancarlosromero/made-in-TaiJuan/projects/ZTASIC/local_flow; R=/Users/juancarlosromero/made-in-TaiJuan/projects/ZTASIC/06_exotic_cells
I=$R/instrument; TTDEF=$LF/tt-support-tools/tech/sky130A/def/tt_block_1x2_pg.def; export PATH="$LF/venv_tt/bin:$PATH"; T=$(command -v gtimeout || command -v timeout)
d=$LF/misfit34_core; rm -rf $d; mkdir -p $d/runs/core; cp $I/misfit33/{config.json,e7_decoder.v,misfit_core.v,misfit33_core.v} $d/
python3 $I/misfit34/gen_def.py $TTDEF $d/core_template.def 36
python3 - $d <<'P'
import json,sys
d=sys.argv[1]; c=json.load(open(d+"/config.json")); c["DIE_AREA"]="0 0 161.00 97.92"; c["ROUTING_OBSTRUCTIONS"]=["met4 0 0 161 90.88"]; json.dump(c,open(d+"/config.json","w"),indent=2)
P
echo "empieza $(date '+%Y-%m-%d %H:%M:%S %Z')"
(cd $d && $T 1500 librelane --pdk-root ../pdk_host --docker-no-tty --dockerized --run-tag core --force-run-dir runs/core config.json > "$1" 2>&1); rc=$?
if [ $rc = 124 ]; then for id in $(docker ps -q --filter ancestor=ghcr.io/librelane/librelane:3.0.14); do docker inspect -f '{{.Mounts}}' $id | grep -q "$d" && docker stop $id >/dev/null 2>&1; done; fi
echo "acaba $(date '+%Y-%m-%d %H:%M:%S %Z') rc=$rc"
