#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# MISFIT-35: both KLayout rule decks of the PDK (the manufacturing deck, and the full deck with its front-end checks switched on,
# as generator/run.sh does) on one GDS. Usage: SKY130A=<path> ./klayout.sh <gds> <top cell> <out dir>   -> one line, and the reports
set -e
G=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); T=$2; mkdir -p "$3"; O=$(cd "$3" && pwd); : "${SKY130A:?}"
docker run --rm -e T="$T" -v "$G":/in.gds:ro -v "$O":/work -v "$SKY130A":/pdk:ro hpretl/iic-osic-tools:2025.07 --skip bash -c '
  cd /work
  klayout -b -rd input=/in.gds -rd top_cell=$T -rd report=/work/mr.lyrdb -rd feol=true -rd beol=true -rd offgrid=true -r /pdk/libs.tech/klayout/drc/sky130A_mr.drc > mr.log 2>&1 || true
  sed "s/^FEOL    = false/FEOL    = true/" /pdk/libs.tech/klayout/drc/sky130A.lydrc > /tmp/full.lydrc
  klayout -b -rd input=/in.gds -rd topcell=$T -rd report=/work/full.lyrdb -r /tmp/full.lydrc > full.log 2>&1 || true' 2>&1 | grep -v "^\[INFO\]" || true
cuenta() { python3 - "$1" <<'P'
import re,sys,collections,os
p=sys.argv[1]
if not os.path.exists(p): print("sin informe"); raise SystemExit
t=open(p).read(); c=collections.Counter(re.findall(r"<item>\s*<tags/>\s*<category>'?([^<']*)'?</category>", t)) or collections.Counter(re.findall(r"<category>([^<]*)</category>\s*<cell>", t))
n=t.count("<item>"); print(f"{n}" + (" (" + ", ".join(f"{k}: {v}" for k,v in c.most_common(6)) + ")" if n else ""))
P
}
echo "$T | KLayout mr: $(cuenta "$O/mr.lyrdb") | KLayout full: $(cuenta "$O/full.lyrdb")"
