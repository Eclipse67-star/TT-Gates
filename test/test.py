# SPDX-FileCopyrightText: © 2024 Tiny Tapeout
# SPDX-License-Identifier: Apache-2.0

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles


@cocotb.test()
async def test_project(dut):
    dut._log.info("Start")

    # Set the clock period to 10 us (100 KHz)
    clock = Clock(dut.clk, 10, units="us")
    cocotb.start_soon(clock.start())

    # Reset sequence
    dut._log.info("Reset")
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 10)
    dut.rst_n.value = 1

    dut._log.info("Testing NAND (uo_out[0]) and AND (uo_out[1])")

    # Test vectors: (a, b, expected_y_nand, expected_x_and)
    test_vectors = [
        (0, 0, 1, 0),
        (0, 1, 1, 0),
        (1, 0, 1, 0),
        (1, 1, 0, 1),
    ]

    for a, b, exp_y, exp_x in test_vectors:
        # Drive a on ui_in[0] and b on ui_in[1]
        dut.ui_in.value = (b << 1) | a

        # Wait 1 clock cycle for signals to settle (works in RTL & Gate-Level)
        await ClockCycles(dut.clk, 1)

        uo_val = int(dut.uo_out.value)
        actual_y = uo_val & 1          # uo_out[0] -> NAND
        actual_x = (uo_val >> 1) & 1   # uo_out[1] -> AND

        dut._log.info(f"a={a}, b={b} -> uo_out[0](NAND)={actual_y}, uo_out[1](AND)={actual_x}")

        assert actual_y == exp_y, f"NAND mismatch for a={a}, b={b}: expected {exp_y}, got {actual_y}"
        assert actual_x == exp_x, f"AND mismatch for a={a}, b={b}: expected {exp_x}, got {actual_x}"
        assert (uo_val & 0b11111100) == 0, f"Unused uo_out[7:2] pins are not 0: {bin(uo_val)}"

    dut._log.info("All test vectors passed!")
