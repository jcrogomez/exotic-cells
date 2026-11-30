# SPDX-License-Identifier: Apache-2.0
"""MISFIT-35: the seat register and the old register map on the placed block's gate netlist (functional cell models, unit delay).
Same checks as misfit33/test/test_seat.py, without looking inside the block. Runs after test_reader2.py, unchanged."""
import cocotb
from test_misfit import wr, rd, wait_idle, ENMASK, CTRL, CHSEL, SRC, CMD, TMO, STATUS, ARM, START, SRC_CELL, ST_TMO_A
from test_reader2 import reset, pins, SEAT


@cocotb.test()
async def g01_seat_reads_back(dut):
    await reset(dut)
    assert await rd(dut, pins(SEAT)) == 0
    for v, want in ((0x43, 0x43), (0x7F, 0x7F), (0xFF, 0x7F), (0x00, 0x00)):
        await wr(dut, pins(SEAT), v)
        assert await rd(dut, pins(SEAT)) == want, hex(v)


@cocotb.test()
async def g02_old_map_untouched(dut):
    await reset(dut)
    assert await rd(dut, 0) == 0x4D
    before = [await rd(dut, a) for a in range(16)]
    await wr(dut, pins(SEAT), 0x55)
    assert [await rd(dut, a) for a in range(16)] == before
    for a, v in ((ENMASK, 0xF), (CHSEL, 3), (SRC, 2), (TMO, 9), (0xE, 0x21), (0xF, 0x07), (CTRL, ARM)):
        await wr(dut, a, v)
    assert await rd(dut, pins(SEAT)) == 0x55
    assert [await rd(dut, a) for a in (4, 2, 3, 5, 0xE, 0xF)] == [0xF, 3, 2, 9, 0x21, 0x07]
    for a in range(0x11, 0x20):
        assert await rd(dut, pins(a)) == 0, hex(a)


@cocotb.test()
async def g03_seat_write_ignored_while_busy(dut):
    await reset(dut)
    await wr(dut, pins(SEAT), 0x41)
    await wr(dut, ENMASK, 1); await wr(dut, CTRL, ARM); await wr(dut, CHSEL, 0); await wr(dut, SRC, SRC_CELL); await wr(dut, TMO, 10)
    await wr(dut, CMD, START)
    assert int(dut.uio_out.value) & 0x80
    await wr(dut, pins(SEAT), 0x46)
    assert int(dut.uio_out.value) & 0x80, "the write must land while busy for this test to mean anything"
    await wait_idle(dut)
    assert await rd(dut, pins(SEAT)) == 0x41
    assert (await rd(dut, STATUS)) & ST_TMO_A
