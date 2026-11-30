#!/bin/bash
# MISFIT-34, desarrollo: los cinco mutantes del ensamblado, tres a la vez, y el precheck de la tesela sana. Uso: dev_mut.sh > dev_mut.txt
cd "$(dirname "$0")"; E=$PWD; LF=/Users/juancarlosromero/made-in-TaiJuan/projects/ZTASIC/local_flow; I=$E/../../../instrument/misfit34
export SKY130A=$LF/pdk_host/ciel/sky130/versions/8afc8346a57fe1ab7934ba5a6056ea8b43078e71/sky130A TTDEF=$LF/tt-support-tools/tech/sky130A/def/tt_block_1x2_pg.def E LF I
echo "inicio $(date '+%Y-%m-%d %H:%M:%S %Z')"
printf '%s\n' noGND2 noVDD2 selcruz noGND1 noEN | xargs -P 3 -I{} bash -c '$I/lvs.sh $LF/misfit34_core/runs/core/final $E/../../misfit29/macro_p1 $E/tile_{} {} 2>&1 | tail -1'
D=$LF/misfit34_tile_dev; rm -rf $D; mkdir -p $D/tt_submission; sed 's/misfit04/misfit34/g; s/MISFIT-04 stage 1 tile trial/MISFIT-34 tile trial/' $LF/misfit04_tile/info.yaml > $D/info.yaml
cp $E/tile_v0/tt_um_misfit34.gds $E/tile_v0/tt_um_misfit34.lef $D/tt_submission/; cp $I/top_ref.v $D/tt_submission/tt_um_misfit34.v
docker run --rm -v tt_nixstore:/nix -v $LF:$LF -w $LF/tt-support-tools/precheck -e PDK_ROOT=$LF/pdk_precheck -e PDK=sky130A \
  -e PATH=/nix/store/vh04crlv3qbvpb9bfp4z9rx3pzki8bpk-klayout-0.30.8/bin:/nix/store/6l3292h1mpwmjcqrjmlmrk6mby92hy28-magic-vlsi-8.3.568/bin:/usr/local/bin:/usr/bin:/bin \
  tt-precheck-local:ttsky26d python precheck.py --gds $D/tt_submission/tt_um_misfit34.gds --tech sky130A > $D/precheck.log 2>&1 && pc=pasa || pc=FALLA
cp $LF/tt-support-tools/precheck/reports/results.md $E/precheck_dev.md 2>/dev/null; echo "precheck: $pc; fallan: $(grep '❌' $E/precheck_dev.md | cut -d'|' -f2 | tr -s ' ' | paste -sd, -); pasan: $(grep -c '✅' $E/precheck_dev.md)"
echo "fin $(date '+%Y-%m-%d %H:%M:%S %Z')"
