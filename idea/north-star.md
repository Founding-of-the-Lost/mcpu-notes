# MCPU: what we are making (north star)

The project's guiding document, started 2026-12-09 and kept as written then (lightly edited for publication).
It was the thing to read before planning any work. The project was paused the next day; see
[`../retrospective/`](../retrospective/).

## The idea, in the owner's words (the origin)

Working with a microcontroller, outputting an image took too much compute. That led to small GPU-like modules, then to
what a GPU really is: many lanes doing the same thing at once instead of one thing after another. Next step: use
that for GPIO instead of pixels. Take in many sensors at once, sort them all at once, and **note when changes
happen**. Then apply it to memory: instead of reading bit by bit, read all of it at once in parallel to multiply the
read speed. Build it from **a line of registers and comparators** that do basic checks and **relay only the
information that is needed, because most of the memory never changes.**

## THE CORE IDEA (owner, 2026-12-09, in their words): "use GPIO like a GPU does pixels"

A GPU for I/O. One small program (like a shader) runs on every lane at once, where a lane is a pin, a sensor or a
memory word. Lanes are event-driven (they work only when their input changes) and **very dynamic** (programs reload
instantly, no rebuild). The same engine does sensors or memory. SCN2 (the memory change filter) is just *one program*
such an engine would run.
- Related existing things:
  - FPGAs (the raw form, but a rebuild per change);
  - RP2040/RP2350 PIO (closest in spirit, but small);
  - XMOS xCORE, TI PRU, NXP FlexIO ("software-defined I/O");
  - CGRAs / FPGA overlays (instantly reprogrammable unit arrays).
- Possibly distinctive combination: a shader-style SIMD model + event-driven lanes + instant reload + pins *or*
  memory. Not searched specifically yet; don't claim novelty.
- Prototype path on the Kintex-7: a lane array (64-256 lanes) as an overlay, one bitstream, programs loaded over
  PCIe. First demo: some lanes decode serial, some count pulses, some watch memory, then a live program swap. Risks:
  open-toolchain timing; how many free board I/O pins there are.

### Research verdict on the core idea (2026-12-09 web search)
- Prior art:
  - **NXP/Freescale eTPU**: event-driven programmable I/O channels, 32 per module, in cars for 20+ years;
  - RP2350 PIO: 12 state machines, 32 instructions per block;
  - GreenArrays GA144: 144 clockless cores, only 22 with pins;
  - ALICE detector readout: 1600 fixed-function channels per FPGA;
  - FPGA overlays and on-demand I/O controllers;
  - patent US11582304: per-channel blocks + a shared batch block.
- **A design lesson**: one processor per pin wastes hardware, because I/O events are sparse. The proven shape is
  **cheap change comparators on every pin or word -> an event queue -> a small pool of programmable workers**
  (batched GPU-style), reprogrammed instantly. The owner's comparators are what make the worker pool affordable.
- Verdict: technically sound and buildable on the Kintex-7 (hundreds of comparators, 8-32 workers). Not new as a
  concept. Worth it as a project and a tool. Any commercial value needs a specific niche (more channels or more
  flexibility than PIO/eTPU, no rebuild, pins *and* memory).

## The bigger vision (owner, 2026-12-09)

Many of these units that **change dynamically** and are **linked together to form something like a neural net**.
That is event-driven or neuromorphic computing, and the state filter is its core principle. Closest prior art:
- Delta networks / DeltaRNN (Neil, Delbruck et al. ~2017; there is an FPGA version);
- spiking neural networks: Intel Loihi (on-chip learning), IBM TrueNorth, SpiNNaker, BrainChip Akida;
- event cameras (same Zurich lineage: sensor to change events);
- cellular neural networks (Chua 1988).

Not new, but this is where the idea fits best: "nothing changed = no work" is the whole win and no MMU competes.
It would also run on-chip in the FPGA (DSPs + BRAM), with no PCIe or DDR3 bottleneck. The memory-mirror card work
was a detour from this vision. Its skills carry over.

## The goal (owner, 2026-12-09): make the PC better, not beat it

The card is a helper like a GPU or a NIC. The main test for every result is: **"is the PC better *with* the card than
without it?"** (CPU freed, memory traffic avoided, reaction time to events, more work done alongside). "Card vs CPU"
races are secondary. Where it can help: data that comes from outside the CPU (sensors, signals, instruments, streams),
filtered at the door. Where it can't: data the PC's own programs write (the MMU already tracks that almost for free).

## What it is, in one line

**A hardware state filter:** simple parallel comparators placed at the state (memory, sensors, pins) that pass on
only real state *transitions*. Nothing goes out when nothing changes.

- It is not a compute engine. IRAM (Berkeley 1997), HPIM (2026) and UPMEM bring *processors* to memory to
  *calculate*. The MCPU's job is to decide *what is worth reporting*.
- Clearer outside names: "hardware change filter" or "report-by-exception engine". "State filter" means a Kalman-type
  estimator to many engineers.
- Related existing pieces, each tied to one domain:
  - report-by-exception, OPC UA DataChangeFilter and send-on-delta (industrial and sensor software);
  - change data capture (databases);
  - event cameras (pixels);
  - pin-change interrupts (a few GPIO pins);
  - MMU dirty bits and Intel PML (memory, by 4 KB page, by write).
  - **Prior-art search 2026-12-09 (web, not a patent search): the core idea is NOT new. Every main part exists:**
    - device-side 64 B dirty tracking: VMware Project PBerry (HotOS 2019) + patents US11947458, US11099871,
      US11126464; Mellanox US11836083; NVIDIA GPU Snapshot; DiCA;
    - value comparison (real changes, not writes) at the memory controller: the silent-store patent family
      US9594558 (compare old/new, skip, bitmap) and US7571286; Lepak/Lipasti silent stores (~2000, 20-68% of
      stores are silent); PageCmp (in-DRAM comparator, result only);
    - only-changed output in a shipping product: the ASPEED BMC video engine (frame diff, changed blocks only);
    - GPIO/sensors: logic-analyzer transitional mode (Signal Tap, HP, Enxor, zlogan), FPGA sensor-event patents,
      event cameras;
    - CXL: device-side hotness monitoring is being standardized; no standard change tracking found.
  - Not found: one general device combining value compare + any writer + async push + capacity that scales with
    memory. Any novelty is in the combination or a specific application, not the concept. A professional patent search
    is needed before any commercial step. VMware's dirty-line patents and the silent-store patents are directly
    relevant.

## The claims worth protecting (what would make it matter)

1. **Real changes, not writes.** Report only when the value actually differs, at 64 B or finer. The MMU flags any write.
2. **Any writer.** It works for data the CPU didn't write (devices, sensors, the card's own logic), where the MMU,
   soft-dirty, userfaultfd and write-watch see nothing.
3. **Cost follows change, not size.** Checking capacity grows with the memory, because the comparators work in
   parallel. Output and the host's work grow only with real changes. A CPU scan grows with memory size.
4. **Async.** The filter runs by itself and pushes transitions. The host doesn't drive each step.

## What we have actually built (as of 2026-12-09, v38 image, 20 MHz C11)

- A Kintex-7 PCIe card (open toolchain), currently a **Gen1 x1** link (~141 MB/s measured).
- 1 GB DDR3 with **SCN2**: it marks every 64 B line *written* by the on-card test writer (a bytemap plus an on-chip
  summary). On request it DMAs only the marked lines into a fenced host ring.
- The MCPU Lab GUI: validation, change mirror, PC-free, and a spot-the-difference race.
- **Honest status: this is "track writes + relay", host-driven.** It is close to MMU dirty tracking at 64 B, on the
  card's memory. It is *not yet* a state filter:
  - it doesn't compare values;
  - it doesn't run asynchronously;
  - its only writer is synthetic.

## Evidence so far (keep the negatives)

- The 1 GB experiment passed its own criteria: 59x wall at 1% vs copying 1 GB over PCIe + diff. That baseline is
  flattered by the slow link.
- Against data already in host DDR5 (i7-14700, ~72 GB/s), the CPU ties or wins at 1% or more. The card wins with a
  few changes: ~1.9 ms vs ~27.8 ms per round for 50 x 4 KB changes.
- A friend's critique, accepted: when the CPU makes the writes, MMU dirty tracking (soft-dirty, userfaultfd-WP,
  GetWriteWatch) does our current job almost for free. The race would likely be lost to a write-tracking CPU.
- Bugs found in our own measurements (fixed): the producer count was per line vs per clump; the seed replay.
  Lesson: check primary sources and make both sides do identical work.

## The plan that follows from this (in order)

1. **Strongest CPU opponent first** (PC only): Windows write-watch in the app, plus WSL soft-dirty and
   userfaultfd-WP async. That sets the honest bar.
2. **Make it a real state filter:** compare old and new values at the write port and mark only real changes. Show it
   ignoring same-value rewrites, which the MMU can't do. Cost: a read before each write.
3. **Async push:** the card sends transitions by itself. Measure freshness and host CPU, against a write-watch
   polling loop.
4. **Scaling chart:** the same changes over 64 MB to 1 GB. The CPU climbs, the card stays flat. Possible with
   today's card.
5. Later or optional:
   - a natural workload with whatever change rate falls out;
   - a real external writer (sensor or stream);
   - a link at x4;
   - the original GPIO/sensor version of the filter.

## Guardrails (how we keep our eye on the ball)

- Ask of every task: **does this move one of the four claims?** If not, it's momentum. Name it and ask.
- Every showcase states its fair opponent and where the card loses. The owner doesn't want the card made to look better.
- Compare against the best CPU method, not a convenient one, and give both sides identical work.
- Don't let the GUI and the toolchain work crowd out the idea.
- A walk (`walks.md`) before big or irreversible steps.
