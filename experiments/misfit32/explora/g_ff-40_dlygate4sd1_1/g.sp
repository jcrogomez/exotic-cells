* MISFIT-32 exploracion: generador de fases de celdas, solo, ff -40 C, retardo dlygate4sd1_1
.lib /pdk/libs.tech/ngspice/sky130.lib.spice ff
.include /pdk/libs.ref/sky130_fd_sc_hd/spice/sky130_fd_sc_hd.spice
.temp -40
Vd vdd 0 1.8
Vck ck 0 pulse(0 1.8 2n 0.2n 0.2n 9.8n 20n)
Ven en 0 1.8
Xand ck en 0 0 vdd vdd ckg sky130_fd_sc_hd__and2_1
Xinv ckg 0 0 vdd vdd ckb sky130_fd_sc_hd__inv_1
Xn1 ckb p2d 0 0 vdd vdd p1 sky130_fd_sc_hd__nor2_1
Xn2 ckg p1d 0 0 vdd vdd p2 sky130_fd_sc_hd__nor2_1
Xd1 p1 0 0 vdd vdd p1d sky130_fd_sc_hd__dlygate4sd1_1
Xd2 p2 0 0 vdd vdd p2d sky130_fd_sc_hd__dlygate4sd1_1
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
