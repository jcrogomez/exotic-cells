#!/bin/bash
# MISFIT-34, pasada oficial: (1) el nucleo colocado de nuevo desde cero con la plantilla de misfit34; (2) la tesela sana y seis
# mutantes (reglas, LVS, continuidad de masa); (3) el precheck de Tiny Tapeout sobre la tesela sana. Uso: corre.sh > corre.out
cd "$(dirname "$0")"; H=$PWD; LF=/Users/juancarlosromero/made-in-TaiJuan/projects/ZTASIC/local_flow; I=$H/../../instrument/misfit34
export SKY130A=$LF/pdk_host/ciel/sky130/versions/8afc8346a57fe1ab7934ba5a6056ea8b43078e71/sky130A TTDEF=$LF/tt-support-tools/tech/sky130A/def/tt_block_1x2_pg.def H LF I
echo "inicio $(date '+%Y-%m-%d %H:%M:%S %Z')"
$I/harden.sh $H/harden.log
F=$LF/misfit34_core/runs/core/final
if [ ! -f $F/metrics.json ]; then echo "el nucleo no cerro: no hay tesela"; echo "fin $(date '+%Y-%m-%d %H:%M:%S %Z')"; exit 0; fi
mkdir -p bloque && cp $F/gds/misfit33_core.gds $F/lef/misfit33_core.lef $F/pnl/misfit33_core.pnl.v $F/metrics.json bloque/
printf '%s\n' ok noGND2 noVDD2 selcruz noGND1 noEN selabierto | xargs -P 3 -I{} bash -c '$I/lvs.sh $LF/misfit34_core/runs/core/final $H/../misfit29/macro_p1 $H/tile_{} {} 2>&1 | tail -1' | sort > tesela.txt
cat tesela.txt
D=$LF/misfit34_tile; rm -rf $D; mkdir -p $D/tt_submission; sed 's/misfit04/misfit34/g; s/MISFIT-04 stage 1 tile trial/MISFIT-34 tile trial/' $LF/misfit04_tile/info.yaml > $D/info.yaml
cp tile_ok/tt_um_misfit34.gds tile_ok/tt_um_misfit34.lef $D/tt_submission/; cp $I/top_ref.v $D/tt_submission/tt_um_misfit34.v
docker run --rm -v tt_nixstore:/nix -v $LF:$LF -w $LF/tt-support-tools/precheck -e PDK_ROOT=$LF/pdk_precheck -e PDK=sky130A \
  -e PATH=/nix/store/vh04crlv3qbvpb9bfp4z9rx3pzki8bpk-klayout-0.30.8/bin:/nix/store/6l3292h1mpwmjcqrjmlmrk6mby92hy28-magic-vlsi-8.3.568/bin:/usr/local/bin:/usr/bin:/bin \
  tt-precheck-local:ttsky26d python precheck.py --gds $D/tt_submission/tt_um_misfit34.gds --tech sky130A > precheck.log 2>&1 && pc=pasa || pc=FALLA
cp $LF/tt-support-tools/precheck/reports/results.md precheck_results.md 2>/dev/null
echo "precheck: $pc; pasan $(grep -c '✅' precheck_results.md); fallan $(grep -c '❌' precheck_results.md)" > precheck.txt; cat precheck.txt
python3 analiza34.py > m34.txt 2>&1; cat m34.txt
echo "fin $(date '+%Y-%m-%d %H:%M:%S %Z')"
