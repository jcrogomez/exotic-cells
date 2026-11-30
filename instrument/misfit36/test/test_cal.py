# SPDX-License-Identifier: Apache-2.0
"""MISFIT-36: the calibrator register (0x11), the divider and the two phase generators, on the block's own RTL (test top B) with
the PDK's functional cell models. What a pass shows: which phases move, at what frequency, and that the two phases of a seat are
never high together at a settled instant. Nothing about real delays: the functional models have none."""
import cocotb
from cocotb.triggers import ClockCycles, Timer, RisingEdge
from test_misfit import wr, rd, wait_idle, CLK_NS, ENMASK, CTRL, CHSEL, SRC, CMD, TMO, STATUS, ARM, START, SRC_CELL, ST_TMO_A
from test_reader2 import reset, pins

CAL = 0x11
IDLE = 0b110110                                     # per seat: p2 = 1, p1b = 1, p1 = 0
ph = lambda dut: int(dut.ph.value)


@cocotb.test()
async def c01_register(dut):
    await reset(dut)
    assert await rd(dut, pins(CAL)) == 0 and ph(dut) == IDLE
    for v, want in ((0xFF, 0xCF), (0x85, 0x85), (0x4A, 0x4A), (0x00, 0x00)):
        await wr(dut, pins(CAL), v)
        assert await rd(dut, pins(CAL)) == want, hex(v)
    await wr(dut, pins(CAL), 0x84)                  # run, but reader 2 is not enabled: nothing may move
    for _ in range(64):
        await RisingEdge(dut.clk); await Timer(1, units="ns")
        assert ph(dut) == IDLE
    await wr(dut, ENMASK, 1); await wr(dut, CTRL, ARM); await wr(dut, CHSEL, 0); await wr(dut, SRC, SRC_CELL); await wr(dut, TMO, 10)
    await wr(dut, CMD, START)                       # busy on reader 1: a write to 0x11 must be ignored
    await wr(dut, pins(CAL), 0xC2)
    assert int(dut.uio_out.value) & 0x80
    await wait_idle(dut)
    assert await rd(dut, pins(CAL)) == 0x84


async def count(dut, bit, clocks):
    """rising edges of one phase line over a number of clocks, and the worst overlap seen on a 1 ns grid"""
    n = 0; last = (ph(dut) >> bit) & 1; both = 0; bad_b = 0
    for _ in range(clocks * CLK_NS):
        await Timer(1, units="ns"); v = ph(dut)
        for s in (0, 3):
            p1, p1b, p2 = (v >> s) & 1, (v >> (s + 1)) & 1, (v >> (s + 2)) & 1
            both += p1 & p2; bad_b += (p1 == p1b)
        b = (v >> bit) & 1; n += (b and not last); last = b
    return n, both, bad_b


@cocotb.test()
async def c02_frequency_and_which_seat(dut):
    await reset(dut)
    await wr(dut, ENMASK, 2); await wr(dut, CTRL, ARM)
    for seat in (0, 1):
        for k, clocks in ((0, 64), (1, 64), (4, 320), (10, 4096)):
            await wr(dut, pins(CAL), 0x80 | (seat << 6) | k)
            await ClockCycles(dut.clk, 1 << (k + 1)); await Timer(3, units="ns")
            n, both, bad_b = await count(dut, 3 * seat, clocks)
            assert abs(n - clocks / (1 << k)) <= 1, f"seat {seat}, k {k}: {n} rising edges of p1 in {clocks} clocks"
            assert both == 0 and bad_b == 0, f"seat {seat}, k {k}: p1 and p2 high together {both} times, p1b not the complement {bad_b} times"
            other = (ph(dut) >> (3 * (1 - seat))) & 7
            assert other == 0b110, f"seat {seat}, k {k}: the other seat's phases are {other:03b}"
    await wr(dut, pins(CAL), 0x8B)                  # k = 11: beyond the divider, nothing moves
    await ClockCycles(dut.clk, 8)
    n, _, _ = await count(dut, 0, 64)
    assert n == 0
    await wr(dut, pins(CAL), 0x04)                  # stopped
    await ClockCycles(dut.clk, 4)
    assert ph(dut) == IDLE
    await wr(dut, pins(CAL), 0x84); await wr(dut, CTRL, 0)   # running, then disarmed
    await ClockCycles(dut.clk, 4)
    assert ph(dut) == IDLE
