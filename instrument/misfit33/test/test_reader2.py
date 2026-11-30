# SPDX-License-Identifier: Apache-2.0
"""MISFIT-33, test top B: the hardened block's RTL with reader 2's wrapper on slot 1 (behavioural loop: 1000 ns per period in the
low range, 22 ns in the high range). What a pass shows: the core reads reader 2 through the unchanged protocol and drives the
seat lines as documented. Nothing electrical."""
import cocotb
from cocotb.triggers import ClockCycles, RisingEdge
from test_misfit import reset as _reset_unused, wr, rd, rd24, wait_idle, CLK_NS, ENMASK, CTRL, CHSEL, SRC, CMD, TMO, STATUS, CNT_A, CNT_B, ARM, DUAL, START
from cocotb.clock import Clock

SEAT = 0x10
pins = lambda a: (a & 0xF) | ((a >> 4) << 5)
FLAGS = 0x7C                                         # timeout A/B, stuck A/B, refused


async def reset(dut):
    cocotb.start_soon(Clock(dut.clk, CLK_NS, units="ns").start())
    dut.ena.value = 1; dut.ui_in.value = 0; dut.uio_in.value = 0; dut.rst_n.value = 0
    await ClockCycles(dut.clk, 5)
    dut.rst_n.value = 1
    await ClockCycles(dut.clk, 2)


async def read2(dut, src, tmo=16):
    await wr(dut, ENMASK, 2); await wr(dut, CTRL, ARM | DUAL); await wr(dut, CHSEL, 1); await wr(dut, SRC, src); await wr(dut, TMO, tmo)
    await wr(dut, CMD, START)
    await wait_idle(dut)
    return await rd(dut, STATUS), await rd24(dut, CNT_A), await rd24(dut, CNT_B)


@cocotb.test()
async def r01_three_ranges_give_the_period(dut):
    await reset(dut)
    for src, n, t_ns in ((1, 16 - 4, 1000.0), (2, 4096 - 256, 22.0), (3, 1024 - 64, 1000.0)):
        st, a, b = await read2(dut, src)
        assert st & 2 and not st & FLAGS, f"src {src}: status {st:#x}"
        assert abs((b - a) - n * t_ns / CLK_NS) <= 2, f"src {src}: counts {a}, {b}"


@cocotb.test()
async def r02_seat_lines(dut):
    await reset(dut)
    sel = lambda: int(dut.sel.value)
    assert sel() == 0
    await wr(dut, pins(SEAT), 0x43)
    assert sel() == 0, "a seat line is high with the reader disabled"
    await wr(dut, ENMASK, 2); await wr(dut, CTRL, ARM)
    for k in range(7):
        await wr(dut, pins(SEAT), 0x40 | k)
        assert sel() == 1 << k, f"seat {k}: lines {sel():07b}"
    for v in (0x03, 0x47, 0x49, 0x7F):               # not selected, or a seat beyond the seven brought out
        await wr(dut, pins(SEAT), v)
        assert sel() == 0, hex(v)
    await wr(dut, pins(SEAT), 0x45)
    await wr(dut, ENMASK, 1)                          # reader 2 disabled, reader 1 enabled
    assert sel() == 0
    await wr(dut, ENMASK, 2)
    assert sel() == 1 << 5
    await wr(dut, CTRL, 0)                            # disarmed
    assert sel() == 0


@cocotb.test()
async def r03_the_other_reader_stays_idle(dut):
    await reset(dut)
    idle0 = int(dut.s0.value)
    await wr(dut, ENMASK, 2); await wr(dut, CTRL, ARM | DUAL); await wr(dut, CHSEL, 1); await wr(dut, SRC, 1)
    await wr(dut, CMD, START)
    while int(dut.uio_out.value) & 0x80:
        await RisingEdge(dut.clk)
        assert int(dut.s0.value) == idle0, "reader 1's gate lines moved during a reading of reader 2"
    await wr(dut, ENMASK, 1); await wr(dut, CHSEL, 0); await wr(dut, TMO, 6); await wr(dut, CMD, START)
    seen_pre = False
    while int(dut.uio_out.value) & 0x80:
        await RisingEdge(dut.clk)
        assert int(dut.s1_en.value) == 0 and int(dut.s1_pre.value) == 0 and int(dut.s1_src0.value) == 0 and int(dut.s1_src1.value) == 0
        seen_pre = seen_pre or int(dut.s0.value) != idle0
    assert seen_pre, "reader 1's lines never moved: the second half of this test saw nothing"
