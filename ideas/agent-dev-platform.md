# Idea: agent-friendly K7 dev platform (Python) - parked 2026-12-08

Status: **parked**. The owner's decision: finish the 1 GB experiment first, then maybe come back to this.
Fallback context: if MCPU itself "fails", the owner's idea is to crack/document this card fully and make it
"the easiest card to develop on by far". (Written when the project was still closed; in Dec 2026 the owner decided to share it.)

## The idea (owner's)
- Not "Arduino with blocks", and not a new HDL: make the card **designed for AI coding agents to develop on**.
- An agent opening the repo sees a familiar, consistent codebase and does every high-level action from **Python**:
  build, simulate, flash, talk to the card, DMA, read timing.
- Possibly a big repo of everything shareable (own code + findings only: never vendor schematics/UCF/XDC,
  never AMD/Vivado-generated files or vendor stubs).

## The owner's goal behind it (clarified 2026-12-08)
Not a "compute revolution": **get ordinary people ("normal nobodies") interested in and able to engineer on FPGAs**.
Agent in the loop removes the beginner wall (tools, constraints, dead boards with no explanation) and teaches as it
goes; safety rails make it hard to brick the card or crash the PC. Adoption depends on: a cheaply buyable board
(or port to a common one), install in minutes (current setup - WSL, test signing, Secure Boot off - would scare
newcomers; a simulation-only mode with no hardware is a good on-ramp), a "magic" first project, fun examples,
and clear failure messages.

## Why it fits (evidence from v38 work)
Most lost time was friction, not hard engineering: PowerShell/bash/WSL quoting, elevated-only device access
(transcripts to capture output), scripts scattered between /opt and Windows, grepping nextpnr logs for fmax,
a sim OOM-killed because nothing reported WSL memory (15 GB, 3 nextpnr runs at ~4.3 GB each).

## Shape of the API (sketch)
```python
import k7
design = k7.Design("my_filter")          # pins, clocks, PCIe, DDR3 pre-solved
design.add_verilog("rtl/my_filter.v")    # goes into the owner slot
sim = design.simulate(tb="tb/test.py"); assert sim.passed
build = design.build(seeds=8)            # parallel, memory-aware
build.require(margin=0.15)               # guard bands as code
card = k7.open()                         # finds card, handles driver/elevation
card.flash(build, confirm=True)          # hard-gated, bitstream identity checks
card.regs.write(0x40, 1); data = card.dma.read(ring, n=4096)
```
Principles: structured results (JSON/objects, not logs); safety rails in the library (flash/JTAG/bus mastering
need explicit confirmation; our standing rules become code); simulation first, hardware gated; one consistent
repo layout + README written for agents; failure messages that say *why* (e.g. "DDR path via BIST, 10 LUT levels").

## Key design choice
- **Shell + user slot (recommended first)**: PCIe + DDR3 + DMA + mailbox + clocks = fixed proven shell; user/agent
  logic goes in one slot with a standard interface (regs in, DDR port, DMA stream out). AWS F1 shell/CL model.
- Fully composable (any blocks, clocks, pins): roughly 2-3x the work.

## Effort estimate (shell + slot version), in working sessions like ours
| Piece | Sessions | Notes |
|---|---|---|
| Package skeleton, config, WSL/Windows abstraction | 1-2 | removes quoting/path friction |
| Build pipeline (synth -> seeds -> assemble -> audit), JSON timing, guard bands, memory-aware parallelism | 2-3 | mostly exists as v38 scripts |
| Simulation wrapper, structured pass/fail | 1-2 | Verilator testbenches exist |
| Card access from Python (regs, DMA, status) | 2-3 | ctypes to our driver; elevation needs a clean but safe access model |
| Flash/JTAG with safety gates | 1-2 | encodes existing rules |
| v38 -> reusable shell with clean user slot | 2-4 | real engineering: timing must close with unknown user logic |
| Agent-oriented README, examples, self-tests | 1-2 | |
| Proof: a fresh agent builds a new design end to end | 1 | acceptance test |
Total ~10-15 sessions with slack (MVP 8-12). Fully composable + polished: 20-30+.
Traditional team equivalent: shell version 1-3 engineer-months; composable 4-8.

## Risks that can blow the estimate
- **Shell timing closure** with arbitrary user logic (the v38 pain: nextpnr models optimistic, C11 engine spread
  across the die, DDR BIST path). May need floorplanning / pre-routed shell; nextpnr support for that is limited.
- **Build time** ~1 h per seed at 15 GB WSL RAM: slow agent iteration on hardware builds.
- **Windows access model**: non-admin access to the card while keeping the DMA fence guarantees.
- Driver signing for anyone other than the owner.

## Already have (~40-50% of shell-version effort)
Driver (IOMMU remapping, fenced DMA design), DDR3 fast boot (ddrinit), v38 build/assemble/audit scripts with
guard bands, Verilator testbenches + mutants, scn2-host Rust tool (smoke/verify), M3-runbook.md (= manual API).

## Related precedents (for later research)
Alchitry/Lucid (custom HDL: liked by beginners, stayed small; lesson: don't force a new language), IceStudio
(visual, iCE40), apio (one-command build/upload, we use its openXC7), LiteX/Amaranth (Python HW frameworks),
AWS F1 (shell + custom logic).

## "Take back control" list (added 2026-12-09, owner: explore this route if closed-part issues keep biting)
Where closed parts cost us vs where it was our own design:
- Closed: **timing data** (open tools use reverse-engineered Project X-Ray delays; optimistic for long routes ->
  the v38 C11 mailbox path with 8% modelled margin failed on silicon; hence the 15% C11 guard band).
- Closed: **hard blocks** (PCIe, PHASER/IN_FIFO/OUT_FIFO memory-timing blocks) - partial or no open-tool support
  (to verify), which is why a MIG-class DDR3 interface (1600+ MT/s) is out of reach.
- Closed: **vendor-generated PCIe pieces** (private-vendor-interfaces, endpoint-generated) - usable, not ownable/publishable.
- Closed: board docs (pinouts/DDR pieced together); Windows driver signing / test signing / Secure Boot.
- NOT closedness: DDR BIST path 10 LUT levels deep, C11 fabric_engine split across the die (our design/placement).

Options, roughly in order of value:
1. **Measure the real silicon**: on-chip ring oscillators / delay lines / path test circuits to measure actual wire and
   logic delays on our part, compare with nextpnr's model -> replace guessed guard bands with measured ones.
2. **Own the PCIe path**: replace vendor-generated wrapper logic with our own around the PCIE_2_1 hard block.
3. **Linux host path**: no driver signing; full control of DMA/IOMMU.
4. DDR speed: first try LiteDRAM K7DDRPHY at 100 MHz sys (800 MT/s) with recalibration + 1 GiB memtest
   (gen/ddr_sub.py --sys-clk-freq); a hard-block PHY would need open-toolchain work (weeks-months).
