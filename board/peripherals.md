# K7 Base C: everything on the board, and its status

This list was built on 2026-12-22 from the board vendor's schematic, pin files and chip list (not included here). Pin
numbers for each item will go into a LiteX board file once they have been
checked against the schematic.

Status key:
- **Working:** runs with the open toolchain and has been tested on this board.
- **Built:** builds but has not been tested on hardware.
- **Mapped:** the vendor has a pin file.
- **Schematic only:** no pin file yet.

| # | Part | Chip / details | Vendor demo | Status |
|---|---|---|---|---|
| 1 | FPGA | XC7K325T-2FFG676 | - | Working |
| 2 | DDR3, 1 GB | 2x MT41K256M16 | yes | **Working** (k7-ddr3) |
| 3 | PCIe x1 edge | GTX bank, 100 MHz refclk from the slot | XDMA | **Working**, Gen1 x1 (k7-pcie-endpoint) |
| 4 | PCIe x4 | same edge, 4 lanes | XDMA | **Working**: Gen1 x4, all tests pass incl. DMA (2026-12-22); DMA engine v2 ~268 MB/s (2026-12-24) |
| 5 | USB-C "UART" | CH340E, FPGA C22 (TX) / B20 (RX) | uart_eco | **Working** (UARTBone in k7-ddr3) |
| 6 | USB JTAG | FT232H (shows as a Digilent cable), 93LC56 config EEPROM | - | **Working** with Vivado; openFPGALoader not tried |
| 7 | SPI config flash | MX25L256, x4 fast boot | mcs guide | **Working** (fast-boot header) |
| 8 | LEDs | LED1-LED8 (LED1/2 = A23/A24, others include C26, C24, D23, D24) | led_stream | LED1/2 **Working**; all 8 **Built** (LiteX test image, 2026-12-25; not yet tested on the board) |
| 9 | Buttons | KEY1-KEY5 (KEY1 = D26) | key_led | KEY1 **Working** (reset); all 5 **Built** (LiteX test image, 2026-12-25; not yet tested on the board) |
| 10 | Gigabit Ethernet x2 | 2x Realtek RTL8211E, RGMII + MDIO, PHY LEDs | eth1/eth2 loopback | **Built**, both ports, Etherbone and CPU + MAC (LiteX test image, 2026-12-25; not yet tested on the board) |
| 11 | SFP+ cages x2 | SFP 1x2 cage, GTX bank 116, 156.25 MHz GTX clock (SiT9120), TX_DISABLE per port (LOS and rate-select only go to pull-ups) | sfp12 | **Built**: GTX PRBS link test at 1.25 Gb/s on both cages (LiteX test image, 2026-12-25; not yet tested on the board). 1000BASE-X Ethernet misses timing with the open flow |
| 12 | HDMI out #1 | TMDS + DDC (I2C), hot-plug detect, output enable | hdmi_output_test | **Built**: BIOS console, hot-plug and DDC (LiteX test image, 2026-12-25; not yet tested on the board) |
| 13 | HDMI out #2 | TMDS only (no DDC/HPD in the schematic) | hdmi2 demos | **Built**: colour bars (LiteX test image, 2026-12-25; not yet tested on the board) |
| 14 | 0.96" OLED | SSD1306, serial (D0/D1/DC/RST) | microblaze_oled | **Built** (SPI pins) (LiteX test image, 2026-12-25; not yet tested on the board) |
| 15 | TF (microSD) card | 4-bit SD bus (CLK, CMD, DATA0-3) | none found | **Built** (LiteSDCard, SD mode) (LiteX test image, 2026-12-25; not yet tested on the board) |
| 16 | 40-pin header "CAM1" | 3.3 V I/O from bank 16, plus 5 V; also the OV5640 camera connector | ov5640 demos | **Built** as 34 GPIOs (LiteX test image, 2026-12-25; not yet tested on the board); camera not tried |
| 17 | FMC LPC connector | LA00-LA33 pairs, CLK0/CLK1 M2C, GBTCLK0, I2C, PRSNT | none | **Built**: LA00-LA33 as 68 GPIOs + I2C (LiteX test image, 2026-12-25; not yet tested on the board) |
| 18 | SMA connector | **Single-ended clock input** to an MRCC pin (not an antenna) | none | **Built**: frequency meter (LiteX test image, 2026-12-25; not yet tested on the board) |
| 19 | I2C EEPROM | 24LC04B (4 kbit) | iic_eeprom | **Built** (I2C) (LiteX test image, 2026-12-25; not yet tested on the board) |
| 20 | Clocks | 50 MHz system clock, 156.25 MHz GTX clock, PCIe refclk from the slot | pll_clock | 50 MHz and PCIe refclk **Working** |
| 21 | Fan header | Controlled by the STM32 (FAN_CTRL), not the FPGA | - | Leave to the MCU |
| 22 | Power-management MCU | STM32F031: sequences all power rails (DC_EN*), power key, fan, 2 LEDs; SWD pads | - | **Do not touch.** Wrong firmware can stop the board powering up |

## Notes
- **The "antenna" connector is an SMA clock input.** It can feed an external reference clock into the FPGA. It is
  not a radio.
- **The STM32 is not a user peripheral.** It turns the power rails on in order. Leave its firmware alone.
- **Easy targets** (pins mapped, cores exist): LEDs, buttons, OLED, EEPROM, Ethernet, HDMI #1.
- **Harder:** SFP (transceivers plus hardware to test with), camera (needs the module), FMC (needs a mezzanine card).

## Roadmap
The goal is every part above working with the free open toolchain, with English docs and one-command builds. In order:
1. ~~PCIe Gen1 x4 hardware test.~~ Done 2026-12-22; faster DMA engine done 2026-12-24.
2. LiteX board file: written and every part above builds with the open toolchain (2026-12-25). Next: test each
   image on the board, then publish it. Flashing without Vivado (openFPGALoader) is still untried.
3. Ethernet, HDMI, LEDs, buttons, OLED, EEPROM, SD, header, FMC, SMA, SFP test: built, waiting for the board test.
   Two things do not fit the open flow yet: one SoC with DDR3 + Ethernet + HDMI + SD together (too slow), and
   1000BASE-X Ethernet over SFP.
4. Upstream the fixes to openXC7 and the board file to litex-boards (after the board test).
5. Camera (needs the OV5640 module) and FMC mezzanines.

Help is welcome. If you have this board, open an issue with what you tried.
