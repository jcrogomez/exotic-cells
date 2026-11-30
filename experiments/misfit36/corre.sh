#!/bin/bash
# MISFIT-36, pasada oficial: (1) pruebas del RTL y mutante; (2) nucleo con calibrador: 36 filas y, solo si no cierra limpio, 40;
# (3) macro del lector 2 con calibrador y cuatro mutantes; (4) tesela sana y ocho mutantes; (5) precheck; (6) pruebas sobre el
# netlist de puertas del nucleo colocado; (7) los dos decks de KLayout sobre el macro y la tesela. Uso: corre.sh > corre.out
cd "$(dirname "$0")"; H=$PWD; LF=/Users/juancarlosromero/made-in-TaiJuan/projects/ZTASIC/local_flow; I=$H/../../instrument; I6=$I/misfit36
export SKY130A=$LF/pdk_host/ciel/sky130/versions/8afc8346a57fe1ab7934ba5a6056ea8b43078e71/sky130A TTDEF=$LF/tt-support-tools/tech/sky130A/def/tt_block_1x2_pg.def H LF I I6
echo "inicio $(date '+%Y-%m-%d %H:%M:%S %Z')"
$I6/test/run.sh > pruebas.txt 2>&1; tail -3 pruebas.txt
ROWS=""; for r in 36 40; do $I6/harden.sh $H/harden_r$r.log $r; if python3 analiza36.py limpio $r; then ROWS=$r; break; fi; done
echo "filas: ${ROWS:-ninguna}" | tee filas.txt
if [ -z "$ROWS" ]; then python3 analiza36.py > m36.txt 2>&1; cat m36.txt; echo "fin $(date '+%Y-%m-%d %H:%M:%S %Z')"; exit 0; fi
export ROWS; F=$LF/misfit36_core_r$ROWS/runs/core/final; mkdir -p bloque && cp $F/gds/misfit36_core.gds $F/lef/misfit36_core.lef $F/pnl/misfit36_core.pnl.v $F/nl/misfit36_core.nl.v $F/metrics.json bloque/
printf '%s\n' ok noXcal noGNDcal noVDDcal fasecruz | xargs -P 3 -I{} bash -c '$I/reader2/macro/lvs_cal.sh $H/../misfit29/macro_p1 $H/../misfit31/r2cal $H/macro_{} {} 2>&1 | tail -1' | sort > macro.txt; cat macro.txt
printf '%s\n' ok noGND2 noVDD2 selcruz noGND1 noEN selabierto fasecruz fasecorta | xargs -P 3 -I{} bash -c '$I6/lvs.sh $LF/misfit36_core_r$ROWS/runs/core/final $H/macro_ok $H/tile_{} {} $ROWS 2>&1 | tail -1' | sort > tesela.txt; cat tesela.txt
D=$LF/misfit36_tile; rm -rf $D; mkdir -p $D/tt_submission; sed 's/misfit04/misfit36/g; s/MISFIT-04 stage 1 tile trial/MISFIT-36 tile trial/' $LF/misfit04_tile/info.yaml > $D/info.yaml
cp tile_ok/tt_um_misfit36.gds tile_ok/tt_um_misfit36.lef $D/tt_submission/; cp $I6/top_ref.v $D/tt_submission/tt_um_misfit36.v
docker run --rm -v tt_nixstore:/nix -v $LF:$LF -w $LF/tt-support-tools/precheck -e PDK_ROOT=$LF/pdk_precheck -e PDK=sky130A \
  -e PATH=/nix/store/vh04crlv3qbvpb9bfp4z9rx3pzki8bpk-klayout-0.30.8/bin:/nix/store/6l3292h1mpwmjcqrjmlmrk6mby92hy28-magic-vlsi-8.3.568/bin:/usr/local/bin:/usr/bin:/bin \
  tt-precheck-local:ttsky26d python precheck.py --gds $D/tt_submission/tt_um_misfit36.gds --tech sky130A > precheck.log 2>&1 && pc=pasa || pc=FALLA
cp $LF/tt-support-tools/precheck/reports/results.md precheck_results.md 2>/dev/null
echo "precheck: $pc; pasan $(grep -c '✅' precheck_results.md); fallan $(grep -c '❌' precheck_results.md)" > precheck.txt; cat precheck.txt
$I6/run_gl.sh $H/bloque/misfit36_core.nl.v > gl.txt 2>&1; tail -1 gl.txt
{ $I/misfit35/klayout.sh $H/macro_ok/reader2c_macro.gds reader2c_macro $H/kl_macro; $I/misfit35/klayout.sh $H/tile_ok/tt_um_misfit36.gds tt_um_misfit36 $H/kl_tesela; } > klayout.txt 2>&1; grep "KLayout mr" klayout.txt
python3 analiza36.py > m36.txt 2>&1; cat m36.txt
echo "fin $(date '+%Y-%m-%d %H:%M:%S %Z')"
