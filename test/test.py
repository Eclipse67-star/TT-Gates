# SPDX-FileCopyrightText: © 2024 Tiny Tapeout
# SPDX-License-Identifier: Apache-2.0

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles


@cocotb.test()
async def test_project(dut):
    dut._log.info("Start")

    # Set the clock period to 10 us (100 KHz)
    clock = Clock(dut.clk, 10, unit="us")
    cocotb.start_soon(clock.start())

    # Reset sequence (standard for Tiny Tapeout template)
    dut._log.info("Reset")
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 10)
    dut.rst_n.value = 1

    dut._log.info("Testing all 256 combinations of 4-bit addition (a + b)")

    # Exhaustively test all values of a (0..15) and b (0..15)
    for a in range(16):
        for b in range(16):
            # Pack 'b' into upper nibble [7:4] and 'a' into lower nibble [3:0]
            dut.ui_in.value = (b << 4) | a

            # Wait 1 clock cycle for signals to propagate (works for both RTL and gate-level sims)
            await ClockCycles(dut.clk, 1)

            expected = a + b
            actual = int(dut.uo_out.value)

            assert actual == expected, (
                f"Mismatch for a={a}, b={b}: expected {expected} ({expected:#04x}), "
                f"got {actual} ({actual:#04x})"
            )

    dut._log.info("All 256 test cases passed!")
