# Prior art

A web search on 2026-12-09 (not a patent search) found that **every core piece of the idea already exists**.
The project's own November review had already said so. This list is citations only; no third-party papers are
included in this repository.

## Change tracking at the memory side
- **VMware Project PBerry** (HotOS 2019): device-side cache-line (64 B) dirty tracking. Related patents
  US11947458, US11099871, US11126464.
- Mellanox patent US11836083; NVIDIA GPU snapshot work; DiCA.
- **MMU dirty bits** and Intel PML: page-level (4 KB) write tracking, built into every PC.
  Software interfaces: Linux soft-dirty, userfaultfd write-protect, Windows `GetWriteWatch`.
- CXL: device-side hotness monitoring is being standardised. No standard change tracking found.

## Comparing values, not just writes
- **Silent stores**: Lepak and Lipasti, around 2000. 20-68% of stores write the value already there.
- Silent-store patent family: US9594558 (compare old/new, skip, keep a bitmap), US7571286.
- PageCmp: an in-DRAM comparator that returns only the result.

## Only-changed output in shipping products
- **ASPEED BMC video engine**: compares frames and sends only the changed blocks.
- Event cameras: each pixel reports only its own changes.
- Logic analyzers in "transitional" storage mode (Signal Tap, HP, Enxor, zlogan).
- Pin-change interrupts on microcontrollers (a few pins).
- Software: report-by-exception, OPC UA DataChangeFilter, send-on-delta, change data capture in databases.

## Programmable, event-driven I/O
- **NXP/Freescale eTPU**: event-driven programmable I/O channels, 32 per module, in cars for 20+ years.
- **RP2040/RP2350 PIO**: small programmable I/O state machines. Closest in spirit.
- XMOS xCORE, TI PRU, NXP FlexIO ("software-defined I/O").
- GreenArrays GA144: 144 small cores, 22 with pins.
- CGRAs and FPGA overlays: arrays of units that reprogram without a full rebuild.
- Physics detector readout (for example ALICE): over a thousand fixed-function channels per FPGA.
- Patent US11582304: per-channel blocks plus a shared batch block.

## Change-only computation
- **Delta networks / DeltaRNN** (Neil, Delbruck et al., around 2017; an FPGA version exists).
- CBinfer (2017), DeltaCNN (2022): CNN inference on frame differences.
- Differential dataflow (McSherry et al., 2013).
- Spiking / neuromorphic chips: Intel Loihi, IBM TrueNorth, SpiNNaker, BrainChip Akida.
- Cellular neural networks (Chua, 1988).

## Compute near memory (a different goal)
- Berkeley IRAM (1997), UPMEM, and newer processing-in-memory work put *processors* near memory to *calculate*.
  The MCPU idea is narrower: decide *what is worth reporting*.

## What was not found
One general device that combines value comparison, any writer, async push, and checking capacity that grows with
the memory. Any novelty would be in that combination or in a specific application, not in the concept. A real
patent search would be needed before any commercial step.
