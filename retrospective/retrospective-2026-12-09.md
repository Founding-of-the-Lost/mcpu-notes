# MCPU retrospective (2026-12-09)

A reflection document. It covers what the idea was, what was built, what the evidence says, and what was learned.
Written so that you, or an AI helping you later, can pick this up cold. Read it with [`../idea/north-star.md`](../idea/north-star.md).
Lightly edited for publication on 2026-12-16: private paths and machine-specific to-dos were removed.

## 1. The idea, in the owner's words

Working with a microcontroller, outputting an image took too much compute. That led to the thought of small GPU
modules, then to what a GPU really is: many lanes doing the same thing at once. **Use GPIO the way a GPU uses
pixels.** Take in many sensors at once, sort them at once, and **note when changes happen**. Apply the same thing to
memory: read it all in parallel and **relay only what changed, because most of it never changes**. Build it from **a
line of registers and comparators**. Make it **very dynamic**, and let **many units link together into something like
a neural net**. Possibly let it **translate information so you don't need drivers**. The goal was never to beat a
PC; it was to **make the PC better**.

## 2. What was built (October to December 2026), all real and on hardware

Board: Kintex-7 XC7K325T "Base C", built entirely with the open-source toolchain (Yosys + nextpnr-xilinx + prjxray).
Detailed records are in [`../reports/`](../reports/) and [`../reviews/`](../reviews/).

| Phase | What | Key evidence |
|---|---|---|
| Comparison bank (the state filter) | Retained-state parallel comparators that pass only relevant changes | Formally verified, mutation-tested; about **18x** fewer sparse-pipeline cycles for a cached serial consumer (Research paper 1) |
| Exact delta inference | A quantized digit classifier that updates only from changed inputs | **5.356x** fewer cycles for single-pixel changes, 2.02x for drawing, **0.73-0.89x (slower)** for dense or unrelated frames; exact results on 16,230 inferences (Research paper 2) |
| Node fabric v5-v8 | **16 parallel retained-state nodes, reconfigured at runtime without rebuilding**: 15 ops, 32 memory banks, 1,600 routable connections | 6,301 request/reply records, 140,153 ticks, zero mismatches. This was the "dynamic, linked units" idea, working |
| PCIe bring-up (v1-v37) | A working Gen1 x1 PCIe endpoint with bus-mastering DMA, from open tools, after weeks of hard-block forensics | Enumerates from flash; DMA verified; a custom test-signed driver |
| 1 GB experiment (v38) | 1 GB DDR3 + the SCN2 change filter (64 B write tracking, DMA of only the changed lines) | Passed its own criteria: **59x** at 1% vs copying 1 GB over the link; 1000/1000 frames exact |
| MCPU Lab GUI | Validation suite + showcases (change mirror, PC-free, spot-the-difference race) | `v38\mcpu-lab` |

## 3. What the evidence actually says

**True and solid**
- The mechanisms work exactly as designed, and they are verified exact on real hardware many times over.
- Change-only processing saves large amounts of work **when changes are sparse**: 18x, 5.4x, 59x in their own scopes.

**Also true (the negatives, which matter as much)**
- **It is workload-dependent.** For dense or unrelated changes the incremental approach ties or loses (0.73-0.89x).
- **Against a modern PC on its home turf, the card doesn't win.** The i7-14700 scans 1 GB in DDR5 in ~28 ms at ~72 GB/s.
  - The card's DDR3 is ~30x slower, and its link is Gen1 x1 (~141 MB/s measured).
  - At 1% change or more, the CPU ties or wins. The card wins clearly only with a handful of changes (~1.9 ms vs ~27.8 ms per round for 50 changes).
- **When the CPU itself makes the writes, the MMU already does this job almost for free**: soft-dirty, userfaultfd write-protect, Windows GetWriteWatch. A friend pointed this out, correctly. The v38 card is "track writes + relay", which is close to MMU dirty tracking at 64 B.
- **No energy, end-to-end application, GPIO-bottleneck or whole-PC benefit was ever established.**

**Novelty (web prior-art search, 2026-12-09; not a patent search)**
- Every core piece exists already:
  - device-side cache-line dirty tracking: VMware Project PBerry and its patents; Mellanox; NVIDIA GPU Snapshot;
  - value-compare "silent store" detection in memory controllers: patent family US9594558; research from ~2000;
  - only-changed output in shipping silicon: the ASPEED BMC video engine;
  - event-driven programmable I/O channels: NXP/Freescale eTPU, in cars for 20+ years; also RP2040/2350 PIO, XMOS, TI PRU;
  - change-only neural networks: delta networks / DeltaRNN; neuromorphic chips (Loihi, TrueNorth, SpiNNaker, Akida);
  - many-channel per-channel FPGA processing: physics detector readout.
- **The project's own November review had already concluded this:** "Incremental computation, event-driven dataflow,
  change-based neural inference, programmable I/O and FPGA streaming are existing fields. The potential distinct
  contribution is a useful, reproducible programming/state/transport contract and demonstrated application benefit,
  not merely using comparators and registers." December's work re-learned this conclusion the hard way.

## 4. Is it a sham?

No. A sham fakes results or doesn't work. This works, every number is real, and the negative results were reported
as honestly as the positive ones. What turned out to be untrue are two hopes: that the concept was **new**, and that
on this hardware it would **beat** a modern PC. The instinct behind it was good. You independently reasoned your way
to ideas that Berkeley (IRAM, 1997), Wisconsin (silent stores), VMware, NVIDIA, Intel and the Zurich neuromorphic
group pursued. That means you were right, but not first.

## 5. Lessons worth keeping

1. **Decide the fair opponent before building.** The best CPU method (MMU write tracking, data already in DDR5) should have been the bar from day one, not discovered at the end.
2. **"Better with it than without it" is the right test for a helper device,** not "card vs CPU".
3. **Do a prior-art search before investing weeks.** The November review already said "existing fields". Re-read reviews before starting new phases.
4. **Hardware platform limits decide outcomes.** A Gen1 x1 link and DDR3 against DDR5 meant the memory-side direction couldn't win here, whatever the design.
5. **Momentum is the main risk.** Fixing the next bug because it is there (PCIe forensics, timing seeds) consumed most of the time. Ask each step: does it move the core claim?
6. **Measurement hygiene:** we found and fixed real bugs in our own benchmarks (the producer counted lines vs clumps; seed replay). Make both sides do identical work and check primary sources.

## 6. Open threads, if ever resumed

- **The strongest shape of the idea** (from research): cheap change comparators on every pin or word -> an event queue -> a small pool of programmable workers (GPU-like batches), reprogrammed instantly. The comparators are what make the worker pool affordable. node-fabric-v5 is already part of the way there.
- **Where it could genuinely make a PC better:** data born outside the CPU (sensors, signals, instruments), filtered at the door. That pushes it toward DAQ, frame-grabber or SmartNIC territory. The state filter is a *function inside such devices*, not a device category of its own.
- **The useful-tool path:** a "GPU for GPIO" lane engine as a personal tool, for the microcontroller problem that started it.

## 7. Where everything is

- The idea and prior art: [`../idea/`](../idea/).
- Test reports, research write-ups and the Oct-Nov engineering log: [`../reports/`](../reports/).
- The November 2026 review: [`../reviews/`](../reviews/).
- Code and data live in the sibling repositories listed in the [top-level README](../README.md#repositories).
- A full private archive (all sources, logs, images, SHA256-verified) was taken on 2026-12-10. It is not published.
