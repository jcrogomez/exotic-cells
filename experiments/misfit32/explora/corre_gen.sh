#!/bin/bash
# MISFIT-32, exploracion: el generador de fases de celdas, solo, en tres esquinas y con dos celdas de retardo. Uso: corre_gen.sh > gen.txt
cd "$(dirname "$0")"; R=/Users/juancarlosromero/made-in-TaiJuan/projects/ZTASIC; PDK=$R/local_flow/pdk_host/ciel/sky130/versions/8afc8346a57fe1ab7934ba5a6056ea8b43078e71/sky130A
for cfg in "tt 27 dlygate4sd1_1" "tt 27 dlygate4sd3_1" "ss 85 dlygate4sd1_1" "ff -40 dlygate4sd1_1" "ss 85 dlygate4sd3_1" "ff -40 dlygate4sd3_1"; do set -- $cfg; d=g_$1$2_$3; mkdir -p $d; cat > $d/g.sp <<EOF
* MISFIT-32 exploracion: generador de fases de celdas, solo, $1 $2 C, retardo $3
.lib /pdk/libs.tech/ngspice/sky130.lib.spice $1
.include /pdk/libs.ref/sky130_fd_sc_hd/spice/sky130_fd_sc_hd.spice
.temp $2
Vd vdd 0 1.8
Vck ck 0 pulse(0 1.8 2n 0.2n 0.2n 9.8n 20n)
Ven en 0 1.8
Xand ck en 0 0 vdd vdd ckg sky130_fd_sc_hd__and2_1
Xinv ckg 0 0 vdd vdd ckb sky130_fd_sc_hd__inv_1
Xn1 ckb p2d 0 0 vdd vdd p1 sky130_fd_sc_hd__nor2_1
Xn2 ckg p1d 0 0 vdd vdd p2 sky130_fd_sc_hd__nor2_1
Xd1 p1 0 0 vdd vdd p1d sky130_fd_sc_hd__$3
Xd2 p2 0 0 vdd vdd p2d sky130_fd_sc_hd__$3
Xi1 p1 0 0 vdd vdd p1b sky130_fd_sc_hd__inv_1
C1 p1 0 5f
C2 p2 0 5f
C3 p1b 0 5f
.control
tran 10p 60n
meas tran t1f when v(p1)=0.9 fall=2
meas tran t2r when v(p2)=0.9 rise=2
meas tran t2f when v(p2)=0.9 fall=2
meas tran t1r when v(p1)=0.9 rise=3
meas tran tbr when v(p1b)=0.9 rise=2
let m12 = t2r - t1f
let m21 = t1r - t2f
let skb = tbr - t1f
print m12 m21 skb
quit
.endc
.end
EOF
docker run --rm -v $PWD/$d:/w -v $R/06_exotic_cells/tools:/t:ro -v $PDK:/pdk:ro hpretl/iic-osic-tools:2025.07 --skip bash -c "cd /w && sh /t/ngspice_pdk.sh g.sp > g.log 2>&1" >/dev/null 2>&1; echo "$d: $(grep -a '^m12\|^m21\|^skb' $d/g.log | tr '\n' ' ')"; done
