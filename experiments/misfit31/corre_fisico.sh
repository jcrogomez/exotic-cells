#!/bin/bash
# MISFIT-31, parte fisica: genera r2cal de su tabla, reglas (Magic y los dos decks de KLayout), LVS, y dos referencias alteradas.
# Uso: corre_fisico.sh   -> r2cal/, fisico.txt
cd "$(dirname "$0")"; R=/Users/juancarlosromero/made-in-TaiJuan/projects/ZTASIC
export SKY130A=$R/local_flow/pdk_host/ciel/sky130/versions/8afc8346a57fe1ab7934ba5a6056ea8b43078e71/sky130A; GEN=../../generator
{ echo "inicio $(date '+%Y-%m-%d %H:%M:%S %Z')"
  sh $GEN/run.sh $GEN/tables/r2cal.json r2cal 2>&1 | grep "^RESULT" | sed 's/^RESULT/ok:/'
  # mutante 1: en la referencia, las puertas P1 y P2 del puesto 1 cambiadas
  sed 's/^XN1 X P1_1 /XN1 X P2_1 /; s/^XR1 cz1 P2_1 /XR1 cz1 P1_1 /' r2cal/r2cal_ref.spice > r2cal/ref_fases.spice
  REF=ref_fases.spice sh $GEN/run.sh $GEN/tables/r2cal.json r2cal 2>&1 | grep "^RESULT" | sed 's/^RESULT/fases cruzadas:/'
  # mutante 2: en la referencia, el pfet del puesto 0 con el pozo a masa
  sed 's/^XP0 X P1B_0 cz0 VDD /XP0 X P1B_0 cz0 GND /' r2cal/r2cal_ref.spice > r2cal/ref_pozo.spice
  REF=ref_pozo.spice sh $GEN/run.sh $GEN/tables/r2cal.json r2cal 2>&1 | grep "^RESULT" | sed 's/^RESULT/pozo a masa:/'
  sh $GEN/run.sh $GEN/tables/r2cal.json r2cal 2>&1 | grep "^RESULT" | sed 's/^RESULT/ok (final):/'
  echo "capacidad de cableado isla-masa (fF): $(grep '^C' r2cal/r2cal.pex.spice | awk '($2 ~ /^a_/ && $3 == "GND") || ($3 ~ /^a_/ && $2 == "GND") {print $2, $3, $4}' | tr '\n' ';')"
  echo "fin $(date '+%Y-%m-%d %H:%M:%S %Z')"; } > fisico.txt 2>&1
cat fisico.txt
