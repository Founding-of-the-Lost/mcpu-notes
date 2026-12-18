# Kintex-7 "Base C" board: field notes

Facts learned on this board between October and December 2026. Most of them are not in the vendor documentation,
or the documentation gets them wrong. These are our own notes. No vendor schematic, constraint file or manual is
reproduced here; only pin numbers and measured results.

**Verified** means checked against the rendered schematic image, a working bitstream, or a hardware measurement.
Where something is only inferred, it says so.

## Identity
- OpenSourceSDRLab Kintex-7 Base C (C-FMC, REVC). FPGA **XC7K325T-2FFG676**. PCIe x4 edge connector.
- The vendor ships a package with a schematic (13 pages), constraint files and tutorials. Buyers get it from the vendor.
- **Read the schematic as rendered images, not as extracted text.** `pdftotext` shifts the pin-table columns by one
  row. It showed C22/B20 as LEDs and A23 as the PUDC_B strap, and both are wrong. Render a crop instead, e.g.
  `pdftoppm -f 4 -l 4 -r 300 -x 1640 -y 1380 -W 760 -H 1000 -png sch.pdf out`.

## USB ports (two USB-C on the board)
| Connector | Chip | What the PC sees | Use |
|---|---|---|---|
| P1 "JTAG" | FT232HQ | a Digilent-compatible JTAG target in Vivado / openFPGALoader | programming, flash |
| P2 "UART" | **CH340E** | "USB-SERIAL CH340 (COMx)" | serial console, UARTBone |

- Check that a COM port really is the CH340 before sending test traffic. Other USB serial adapters on the same PC
  look similar.
- Plugging P2 in while running is safe: same PC ground, the CH340 runs from the board's 3.3 V, and 39 Ω series
  resistors protect the lines. RTS/CTS are not connected to the FPGA's reset or programming pins.

## Pins (verified)
- Bank 14 (3.3 V):

  | Pin | Net |
  |---|---|
  | G22 | **CLK_50M** (50 MHz main clock) |
  | C22 | **UART_TXD** (FPGA out → CH340 RXD) |
  | B20 | **UART_RXD** (FPGA in) |
  | A23 / A24 | LED1 / LED2 |
  | D26 | KEY1 |
  | B25 | PUDC_B, 1 kΩ to GND |
  | C26, C24, D23, D24 | other LEDs |
  | B24 / A25 / B22 / A22 | SPI flash D0-D3 |
  | C23 | FLASH_CE |
- PCIe:
  - refclk K6/K5;
  - lane 0 RX J4/J3, TX H2/H1;
  - x4 lanes RX J4 L4 N4 R4 / TX H2 K2 M2 P2 (GTX_X0Y3 .. X0Y0);
  - **PERST# on A12 is LVCMOS33.** litex-boards says LVCMOS18, which is wrong.
- DDR3: 71 signals in **HP banks 32 (DQ/DQS/DM) and 33 (address/control/CK)**, VCCO 1.5 V. The vendor's DDR3 pin
  file matches the public litex-boards `opensourcesdrlab_kintex7` platform exactly, so use that.
- VCCAUX_IO is tied to 1.8 V, so it is NORMAL. A HIGH setting in the vendor constraints is a quirk.

## DDR3 (verified 2026-12-08)
- 2x Micron **MT41K256M16** on a 32-bit bus: **1 GiB**. VTT/VREF from a TPS51206. There is no DCI, so reads are unterminated.
- **It works with the fully open flow:**
  - Yosys + nextpnr-xilinx + prjxray;
  - LiteDRAM K7DDRPHY at 1:4;
  - sys clock 80 MHz (DDR3-640).
- Timing is tight: 80 MHz met only on some seeds (the best reached 84.3 MHz). Keep sys at or above about 76 MHz,
  because DDR3 in DLL-on mode needs tCK ≤ 3.3 ns.
- **VREF:** nextpnr writes the SSTL135 internal VREF (675 mV). Patch the FASM to 750 mV for SSTL15.
- **Calibration result** (stable across runs and for at least 8 h):
  - cmd/clk delay 0;
  - write leveling 10 / 10 / 13 / 11 taps;
  - write DQ-DQS windows 9 ± 8, 8 ± 7, 11 ± 7, 10 ± 7;
  - read leveling bitslip 1, delays 23 / 23 / 21 / 21 ± 8 (lanes 0-3, about 78 ps per tap).
- BIST: 1 GiB with 0 errors, write 2.06 GB/s, read 2.09 GB/s.
- LiteDRAM BIST registers are only as wide as the memory (30 bits for 1 GiB), and the address mask is length−1.
  Use lengths that are multiples of 32 MiB, never exactly 1 GiB.
- When running liblitedram on a host, call the `sdram_write_leveling_rst_*` functions first. Otherwise the
  zero-initialised "forced value" tables pin every lane to delay 0.
- Full leveling over the UART takes about 25 minutes. Replaying a saved calibration takes seconds.

## PCIe with the open flow (what it took)
1. **Fast SPI x4 boot header**: the default configuration took about 30 s to load, too slow for BIOS enumeration.
2. **GTX `CPLLREFCLKSEL` constant ties** are dropped by legacy nextpnr `pack_io`. Route them by hand
   (a small FASM patch) and normalise the `IBUFDS_GTE2` IN_USE flag.
3. **`PCIE_INT_INTERFACE` IMUX input delays** must be enabled, as Vivado does (372 features). Without them the link won't train.
4. **PCIe buffer RAMB36: `DOB_REG=1` with `REGCLKB` unconnected** made received TLPs silently vanish. Connect REGCLKB.
   When comparing a working and a failing build, diff every hard-block-adjacent cell, RAM clock pins included.
5. **TX wedge on odd-length memory-write TLPs** (≥3 DWORDs, odd): pad bursts to an even length. The root cause is
   still open (parked).
- Audits worth running on every build: a constant-tie check must report 0 bad; check the GTX and PCIE_2_1 feature counts.
- Details and scripts: the `k7-pcie-endpoint` and `mcpu-pcie-bringup-log` repositories.

## Boot and enumeration rules (on the test PC)
- A PCIe image must be **in flash** to enumerate. A JTAG SRAM load followed by a warm restart never enumerated.
- **A PC Restart does not reload the FPGA.** After flashing, reboot the FPGA (Vivado `boot_hw_device`) and then
  restart the PC.
- Windows "Shut down" with Fast Startup is really hibernate. Use **Restart** for a fresh PCI scan.
- After a JTAG test image, reload the flashed image to put it back. In Vivado 2025.2 the DONE status property is
  `REGISTER.CONFIG_STATUS.BIT14_DONE_PIN`; BIT13_DONE_INTERNAL doesn't exist.
- Disable the card in Device Manager (`pnputil /disable-device`) before it drops off the bus. It stays disabled
  across reboots until `pnputil /enable-device`.
- The driver is test-signed, so Windows needs `bcdedit /set testsigning on` (which needs Secure Boot off) and a
  restart. Turn both back when you are done.

## Flash and JTAG
- Flash: **MX25L256** (Vivado part `mx25l25673g-spi-x1_x2_x4`). Program at **6 MHz** JTAG.
- USB dropouts (FT_Read/FT_Write I/O errors, audible reconnects) were a **bad cable**. A new cable fixed them.
  Kill hw_server between retries.
- Back up the factory flash before writing your own image.

## Never
- Load a vendor example bitstream meant for a different board revision. One of them has the wrong pinout for this board.
- Send test traffic to a serial port without checking that it's the CH340.
