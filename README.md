# MCPU: a hardware change filter on a Kintex-7 board

A hobby FPGA project, October to December 2026. This repository is the hub: the idea, the story, the results,
the reviews and the lessons. The code lives in the [sibling repositories](#repositories).

## The idea in one minute

A GPU is fast because many lanes do the same simple thing at once. The MCPU idea was to **use GPIO the way a GPU
uses pixels**: put a row of registers and comparators next to many sensors, pins or memory words, compare every one
with its last value in parallel, and **pass on only what changed**. Most inputs and most memory don't change most of
the time, so the host should only hear about the few that did.

The project calls this a "state filter". A clearer name is a **hardware change filter**. More in [`idea/`](idea/).

## What was built

All on an OpenSourceSDRLab Kintex-7 "Base C" board (XC7K325T), mostly with the open-source FPGA toolchain
(Yosys + nextpnr-xilinx + prjxray).

1. **On-chip experiments (October).** A formally verified comparison bank. A sparse prefilter pipeline (about 18x
   fewer cycles when inputs are sparse, 1.0x when dense). An exact "delta" digit classifier that only recomputes from
   changed pixels (5.4x faster for single-pixel changes, slower for unrelated frames). A 16-node fabric that can be
   rewired at runtime without rebuilding the FPGA.
2. **A PCIe endpoint built with open tools (October to December).** It took weeks of hard-block forensics to get the
   link to train and the card to enumerate. Result: a working **Gen1 x1** endpoint with bus-mastering DMA into one
   fenced host buffer, and a small test-signed Windows driver. **Gen1 x4** followed in December and works in
   hardware too; a second DMA engine brought a full 256 KB DMA to about 268 MB/s.
3. **1 GB DDR3 change filter (December).** The board's 1 GiB DDR3 running on the open flow, plus a filter that
   tracks every 64-byte line written by an on-card producer and DMAs only those lines to the PC. At 1% changed it
   used **59x less wall time** than copying 1 GB over the link and diffing it on the CPU, with 1000 of 1000 frames
   exact.
4. **MCPU Lab**, a Windows GUI with a validation suite and side-by-side demos against the CPU.

## What was learned

- **The mechanisms work.** Every number above is measured on hardware and checked for exact results.
- **It depends on the workload.** Change-only processing wins big when changes are sparse. With dense or unrelated
  changes it ties or loses.
- **It doesn't beat a modern PC on this hardware.** The test PC (i7-14700, DDR5) diffs 1 GB in about 28 ms. The
  card's DDR3 is about 30x slower and its link is Gen1 x1 (~141 MB/s). With the data already in PC memory, the CPU
  ties or wins at 1% changed and above. The card wins clearly only with a handful of changes.
- **The PC already has this for its own writes.** MMU dirty bits (Linux soft-dirty, userfaultfd, Windows
  `GetWriteWatch`) track CPU writes almost for free. A friend pointed this out, correctly. The 1 GB card is
  "track writes and relay", which is close to that, at 64-byte granularity.
- **It is not new.** Device-side dirty tracking (VMware PBerry), silent-store detection, the ASPEED BMC video
  engine, NXP eTPU, RP2350 PIO, delta networks and neuromorphic chips all cover parts of it. See
  [`idea/prior-art.md`](idea/prior-art.md).
- **It is a good learning platform.** Open-tool PCIe and DDR3 on a Kintex-7, plus the board knowledge in
  [`board/`](board/), are useful on their own.

The full honest account is the [retrospective](retrospective/retrospective-2026-12-09.md).

## Status

Paused as a research idea on 2026-12-10. Continued as a platform: the PCIe Gen1 x4 build links at x4 in hardware and passes all tests, DMA included (2026-12-22).
Everything is being shared as these repositories.

## Repositories

| Repository | What it is | State |
|---|---|---|
| [`mcpu-notes`](https://github.com/Founding-of-the-Lost/mcpu-notes) | This hub: idea, story, reports, reviews, lessons | — |
| [`k7-pcie-endpoint`](https://github.com/Founding-of-the-Lost/k7-pcie-endpoint) | Open-toolchain PCIe Gen1 endpoint with DMA for the Kintex-7 Base C | x1 and x4 verified in hardware; DMA engine v2 at x4: ~268 MB/s full-buffer DMA (2026-12-24) |
| [`k7-pcie-driver`](https://github.com/Founding-of-the-Lost/k7-pcie-driver) | Minimal Windows driver (test-signed): BAR0 access plus one fenced DMA buffer | 1.3.9.0 tested in hardware with the x4 image (2026-12-24); 1.3.8.0 with the 1 GB image |
| [`mcpu-change-filter`](https://github.com/Founding-of-the-Lost/mcpu-change-filter) | The 1 GB DDR3 change-filter experiment: RTL, host tools, results | Passed its own criteria |
| [`k7-ddr3`](https://github.com/Founding-of-the-Lost/k7-ddr3) | DDR3 bring-up on the open flow (LiteDRAM): memtest design, calibration tool, results | 1 GiB passes BIST in hardware |
| [`mcpu-lab`](https://github.com/Founding-of-the-Lost/mcpu-lab) | Windows GUI: validation suite and demos | Works with the 1 GB image |
| [`mcpu-pcie-bringup-log`](https://github.com/Founding-of-the-Lost/mcpu-pcie-bringup-log) | The PCIe history, v1 to v37: every build, failure and fix | History |
| [`mcpu-fabric-experiments`](https://github.com/Founding-of-the-Lost/mcpu-fabric-experiments) | The October on-chip experiments: comparison bank, classifier, node fabric | History |

## Where to start

- **"I have this board and want to use it."** Start with [`board/getting-started.md`](board/getting-started.md), then [`board/peripherals.md`](board/peripherals.md) (everything on the board and its status), then [`board/field-notes.md`](board/field-notes.md), then
  `k7-pcie-endpoint` and `k7-pcie-driver`.
- **"I want the open-toolchain PCIe recipe."** Read the "PCIe with the open flow" section of the field notes, then
  `k7-pcie-endpoint`. `mcpu-pcie-bringup-log` has the full story of how each fix was found.
- **"I want the story."** Read [`retrospective/`](retrospective/retrospective-2026-12-09.md), then
  [`timeline.md`](timeline.md) and the [walks](reflections/walks.md).
- **"I want the numbers."** [`reports/`](reports/) for the October experiments, `mcpu-change-filter` for the 1 GB
  result, and [`reviews/`](reviews/) for the November review.

## In this repository

| Folder | Contents |
|---|---|
| [`idea/`](idea/) | The concept, the prior art, and the project's guiding document (north star) |
| [`retrospective/`](retrospective/) | What was built, what the evidence says, lessons (2026-12-09) |
| [`reflections/`](reflections/) | "Walks": big-picture pauses before major steps |
| [`board/`](board/) | Kintex-7 Base C: full parts list with status and roadmap, plus field notes (pins, PCIe lanes, DDR3, flash, gotchas) |
| [`reports/`](reports/) | October test reports, two research drafts, the Oct-Nov engineering log |
| [`reviews/`](reviews/) | The November 2026 project review and its evidence notes |
| [`plans/`](plans/) | The 1 GB experiment plan and desk model, the GUI plan |
| [`ideas/`](ideas/) | Parked idea: an AI-agent-friendly development platform for this board |
| [`status/`](status/) | Old status snapshots |
| [`timeline.md`](timeline.md) | What happened when |

## Notes

- Much of the work was done together with an AI coding assistant. Some documents (the walks, the review) were
  written by it and say so.
- No vendor files, AMD/Vivado-generated files, bitstreams or third-party papers are included. Private paths were
  replaced with placeholders such as `<NAS>`.
- License: Text, figures and reports: CC BY 4.0, see `LICENSE` (reuse freely, with credit to Founding-of-the-Lost). Code and scripts: MIT, see `LICENSE-CODE`. Third-party parts keep their own licenses: files adapted from LiteX/LitePCIe/LiteDRAM keep their BSD-2-Clause notices, and anything derived from the UCI handwritten-digits dataset stays under CC BY 4.0 with its attribution. No AMD/Xilinx files are included. The code repositories are MIT.
