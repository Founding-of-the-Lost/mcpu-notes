# Getting started with the Kintex-7 "Base C" board

This page is for someone who has just received the board (XC7K325T-2FFG676, sold by OpenSourceSDRLab and others) and
wants to use it with free tools. Everything here was learned on a real board. Details are in
[`field-notes.md`](field-notes.md), and the list of everything on the board with its status is in
[`peripherals.md`](peripherals.md).

## 1. What you need
- **The board.** It can run from its own power input, or sit in a PCIe slot.
- **A USB-C cable to the port marked "JTAG"** (an FT232H chip). This is how you program the FPGA and its flash.
- **Optionally, a second USB-C cable to the port marked "UART"** (a CH340E chip). This is a serial console.
- **A Linux machine or Windows with WSL2.** It runs the open toolchain: Yosys, nextpnr-xilinx (openXC7) and prjxray.
  An easy way to get the tools is the [apio](https://github.com/FPGAwars/apio) packages `oss-cad-suite` and `openxc7`.
- **A programmer:**
  - [openFPGALoader](https://github.com/trabucayre/openFPGALoader) already knows this board
    (`-b opensourceSDRLabKintex7`) and ships the flash helper for this chip.
  - Vivado's free hardware manager also works.

## 2. Before you change anything: back up the flash
The board ships with a demo image in its 32 MB SPI flash (MX25L256). Writing your own image erases it. Read it back
first and keep the file:
- **openFPGALoader:** `openFPGALoader -b opensourceSDRLabKintex7 --dump-flash --file-size 33554432 backup.bin`.
  Check the exact options with `openFPGALoader --help` for your version.
- **Vivado hardware manager:** `readback_hw_cfgmem`.

## 3. The two rules that cost us the most time
1. **Configuration must be fast for PCIe.** The default configuration takes about 30 s, too slow for the PC's BIOS.
   Use a fast SPI x4 boot setting, or the k7-pcie-endpoint fast-boot patch.
2. **A PCIe design only shows up if it is in flash and the PC starts fresh.** Loading it over JTAG and then
   restarting never worked for us. On Windows:
   - Use Start > Restart, not Shut down. With Fast Startup, Shut down is really hibernate.
   - If the card does not appear, power the PC fully off.

Also, when the board is in a PCIe slot, reprogramming the FPGA while the PC runs makes the card vanish from the bus.
On Windows, disable the card in Device Manager first (`pnputil /disable-device <id>`), or the PC may crash.

## 4. First steps, easiest first
| Goal | Where | Needs |
|---|---|---|
| Blink LEDs, serial "hello" | the LiteX board file (`opensourcesdrlab_kintex7` in litex-boards; our extended version is in progress) | JTAG + UART cables |
| Use the 1 GB DDR3 | [k7-ddr3](https://github.com/Founding-of-the-Lost/k7-ddr3) | UART cable |
| PCIe in a PC (Gen1 x1 or x4, with DMA) | [k7-pcie-endpoint](https://github.com/Founding-of-the-Lost/k7-pcie-endpoint) and [k7-pcie-driver](https://github.com/Founding-of-the-Lost/k7-pcie-driver) | PCIe slot; Vivado only to generate the PCIe IP wrapper |
| Ethernet, HDMI, SD card, OLED | planned; see [`peripherals.md`](peripherals.md) | |

## 5. Pins you will want on day one (verified)
| Pin | Signal |
|---|---|
| G22 | 50 MHz clock (LVCMOS33) |
| C22 / B20 | UART TX (FPGA out) / RX (FPGA in) to the CH340E |
| A23 / A24 | LED1 / LED2 |
| D26 | KEY1 |
| A12 | PCIe PERST#, **LVCMOS33** (litex-boards says LVCMOS18, which is wrong) |

## 6. Things not to touch
- **The small STM32 microcontroller** switches the board's power rails on in order, and runs the fan and the power
  button. Wrong firmware there can stop the board powering up.
- **The SMA connector** is a single-ended clock input to the FPGA, not an antenna. Check its bank voltage in the
  vendor schematic before connecting a signal source.

## 7. Getting help
Open an issue on any of the repositories with your board revision, what you ran, and the output.
