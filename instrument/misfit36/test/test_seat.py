# SPDX-License-Identifier: Apache-2.0
"""MISFIT-33, test top A: the seat register behind the fifth address bit. Run after the 13 tests of test_misfit.py."""
import cocotb
from cocotb.triggers import ClockCycles, Timer
from test_misfit import reset, wr, rd, wait_idle, ENMASK, CTRL, CHSEL, SRC, CMD, TMO, STATUS, ARM, START, SRC_CELL, ST_DONE, ST_TMO_A

SEAT = 0x10
pins = lambda a: (a & 0xF) | ((a >> 4) << 5)          # address bit 4 travels on uio[5]


@cocotb.test()
async def s01_seat_resets_to_zero_and_reads_back(dut):
    await reset(dut)
    assert await rd(dut, pins(SEAT)) == 0
    for v, want in ((0x43, 0x43), (0x7F, 0x7F), (0xFF, 0x7F), (0x00, 0x00)):
        await wr(dut, pins(SEAT), v)
        assert await rd(dut, pins(SEAT)) == want, hex(v)
        assert int(dut.seat.value) == want


@cocotb.test()
async def s02_old_map_untouched(dut):
    """A write to 0x10 changes none of the 16 old registers, and a write to each old register leaves the seat alone."""
    await reset(dut)
    before = [await rd(dut, a) for a in range(16)]
    await wr(dut, pins(SEAT), 0x55)
    assert [await rd(dut, a) for a in range(16)] == before
    for a, v in ((ENMASK, 0xF), (CHSEL, 3), (SRC, 2), (TMO, 9), (0xE, 0x21), (0xF, 0x07), (CTRL, ARM)):
        await wr(dut, a, v)
    assert await rd(dut, pins(SEAT)) == 0x55
    for a in range(0x11, 0x20):
        assert await rd(dut, pins(a)) == 0, hex(a)


@cocotb.test()
async def s03_seat_write_ignored_while_busy(dut):
    await reset(dut)
    await wr(dut, pins(SEAT), 0x41)
    await wr(dut, ENMASK, 1); await wr(dut, CTRL, ARM); await wr(dut, CHSEL, 0); await wr(dut, SRC, SRC_CELL); await wr(dut, TMO, 10)
    await wr(dut, CMD, START)                      # the slot never answers: busy for 2^10 clocks
    assert int(dut.uio_out.value) & 0x80
    await wr(dut, pins(SEAT), 0x46)
    assert int(dut.uio_out.value) & 0x80, "the write must land while busy for this test to mean anything"
    await wait_idle(dut)
    assert await rd(dut, pins(SEAT)) == 0x41
    assert (await rd(dut, STATUS)) & ST_TMO_A
