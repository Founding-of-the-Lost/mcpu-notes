# Walks

A "walk" was a pause before a big step: a slow look at the whole project instead of the next bug.
These three were written in December 2026 by the AI coding assistant that did much of the build work with the owner,
so "I" is the assistant and "the owner" is the project's owner. Lightly edited for publication.

## Walk 1 — 2026-12-06 (v37 flashed, waiting for test-signing + restart)

**What we set out to prove:** that hardware change-filtering saves the CPU real work, with honest controls.

**What we actually showed:**
- An open-source toolchain took a Kintex-7 to a working PCIe endpoint that runs the C11 engine byte-identically.
  That's rare. It took weeks of hard-block forensics (delays, RAM clock pins, selector ties) and is publishable
  on its own merits.
- **Control B was honest and it went against us:** a good CPU beats the MCPU on the original benchmarks.
- The change-scan pivot works. But the 18,800x headline is card-memory-vs-card-memory over slow MMIO.
  The fair comparisons are smaller:
  - +20% CPU offload at k16 with 32-byte reads;
  - about 0 at 256 KB if the data lived in host RAM (the CPU diffs 256 KB in ~14 us).
- **DMA:** the card now writes to PC RAM correctly, except for one TX packet shape that wedges it. v37 avoids that shape.

**What we keep circling:** the data the CPU cares about lives in *host RAM*, and the card can't see host writes.
Every win so far needed the data to live on the card first. That's the classic FPGA position: winning when
data is *born* on the card (capture, sensors, network, its own simulation) or is too big for the CPU to scan cheaply.
At 256 KB we are in the CPU's home territory.

**Where I think we've been overcomplicating:**
- Two goals are tangled together. One is "open-source flow does PCIe on K7"; the other is "MCPU idea is worth something".
  They fight each other: every idea experiment costs a seed hunt and a toolchain audit.
- Vivado plus vendor DMA IP could test an idea in a day, for private experiments only (the publishing rule only
  forbids publishing AMD files). The open flow can stay its own showcase track.
- That's the owner's call, but I should have put it on the table weeks ago.

**What I'd do differently:**
- Keep durable work out of temporary folders (fixed today: v37 moved to the project's work folder).
- Trust hardware-shaped tests over lenient models: the PC model accepted any payload, and the odd-length bug hid there.
- Ask for fewer restarts by batching everything into one test window per boot.

**Simplest convincing next proof:**
1. Run the v37 DMA bench and *accept* the predicted ~0 CPU win at 256 KB as a real, reportable result.
2. Then pick one regime where hardware should clearly win, and define the win number before building:
   - **Scale:** DDR3 1 GB, where the CPU diff costs ~90 ms per pass and the card would send only deltas; or
   - **Data born on the card:** an on-card stream filtered before the PC sees it.

**Quiet note:**
- The engineering discipline has been good: observers, simulations, controls, and honest negatives.
- The risk is momentum: fixing the next bug because it's there, not because it moves the main question.

## Walk 2 — 2026-12-08 (M1 passed on hardware, M2 passed in simulation; before integration)

**Did we take Walk 1's advice?** Mostly, yes.
- We accepted the 256 KB break-even as a real result.
- We picked the "scale" regime and wrote the win criteria *before* building: 20x at 1%, bytes ≤1.5x ideal,
  1000-frame byte-exact mirror.
- M0 predicted about 94x wall time and 69x CPU, the latter from a measured apply cost. M1 proved the open flow can drive all 1 GiB of DDR3. M2 proved the
  filter design at full size in simulation.
- On the Vivado-vs-open-flow fork: the open flow cleared the DDR3 hurdle on its own, so that question went quiet.
  Good, but partly lucky.

**The honest question about the 1 GB experiment:** when the data is born on the card and only the card sees the
writes, sending deltas *must* beat copying 1 GB through a straw. Part of the 94x is the slow link, and part is
just "don't copy what didn't change". The result will be true, but it isn't surprising. What makes it *interesting* is the
plan's quiet clause: **the producer is unmodified.** The value is not "deltas are smaller". It is "you get exact,
64-byte-granular change capture for *any* writer on the memory port, for free, without touching its code".
That claim is what M3 should lead with, and it's the one to protect.

**Where that claim connects to the real world** (thinking aloud, not a pitch):
- **Live migration and checkpointing** need dirty tracking at page granularity. Devices that do it in hardware
  exist and matter. We track at 64 B, 64x finer than a 4 KB page.
- **Memory-side accelerators and CXL-style memory** want "what changed" or "what's hot" summaries without CPU scans.
- **FPGA simulations and instruments** whose state a host wants to mirror live.
- None of this changes the next step. It says which numbers will matter later: granularity, bytes over ideal,
  and the empty-sync cost. Raw speed on our Gen1 x1 link matters less.

**What we may be avoiding:** a *real* producer. The synthetic writer lets us pick the 1% and the locality, so it
answers "how does it scale" but not "is 1% realistic". The plan already mentions a cellular automaton. I think
M3 should include one natural workload, even a simple one, and report whatever change rate falls out of it, even
if it's ugly. The same honesty as control B.

**What went wrong today, and the pattern:** every mistake today was mine, and the same kind.
- I trusted a summary claim that a different USB serial adapter was the board UART.
- I trusted extracted PDF text over the schematic image.
- I trusted a "pass" while forced-zero delays sat under it.
- A failed build silently left a stale exe to run.
- I sized a BIST length without checking the register width.

The fix is cheap: check the *primary source* (the rendered schematic, the device manager entry, the register
width, the log line that looks odd) before acting, and make tools fail closed. The forced-delay catch is the
model: a "delay: 00" that didn't match its own scan, noticed because the output was read, not just its verdict.

**On "we may know more about this board than anyone":** probably true in the narrow sense, and it's an asset
the owner owns. It is scattered across notes, result files and logs. A single private "K7 Base C field
notes" document would make it durable and useful:
- the pin truths;
- the DDR3 delays;
- the PCIe hard-block fixes;
- the VREF patch;
- the UART/JTAG ports;
- what the vendor docs get wrong.

**Overcomplication risk in the next step:** integration is the riskiest step since PCIe bring-up, because it touches the
image that took weeks to stabilise. The tempting big moves are to resize BAR0, add a soft CPU or redo DDR init over PCIe.
The quiet path is better:
- keep BAR0 4 KB and put SCN2's ~0x60 bytes of registers into SCN1's window in a separate "1 GB" image;
- keep DDR3 init on the UART (fast mode that loads the M1 delays, seconds instead of 25 min);
- run SCN2 in the DDR3 clock and cross only the register bus and the DMA stream.

The PCIe side then changes as little as possible, and if PCIe still enumerates, every other problem is ours to debug at leisure.

**Simplest convincing next proof:** one image (v37 + LiteDRAM + SCN2), one flash, one restart.
1. Fast DDR init over UART.
2. FULL sync to seed the mirror.
3. 1000 frames of 1% scattered, checked byte for byte.
4. The A/B/C numbers.
5. Then one natural workload.

If that lands, the result is the claim: unmodified writer, exact 64 B change capture, ~100x less data and CPU.

**Quiet note:** the pace today was high and the work was good, but the owner asked to "see what we can
accomplish", not to go fast. Worth keeping the habit of a walk before each big irreversible-ish step. Flashing
the integrated image is the next one.

## Walk 3 — 2026-12-08 (same moment as Walk 2, a different lens: the person and the path, not the circuit)

Nothing has changed in the project since Walk 2, so this walk doesn't re-walk the technical ground. It looks at
the things around the project.

**What the owner actually has right now.** Not a product, and not yet a result anyone else has seen. But a stack of
things that are hard to get:
1. An open-source flow that does PCIe and DDR3 on a Kintex-7.
2. A change-capture design proven in simulation at 1 GB.
3. Honest negative results that show where the idea does *not* win.
4. Board knowledge the vendor doesn't publish.

Items 1 and 4 are valuable even if the MCPU idea fizzles. Item 3 is what makes item 2 believable.

**What "make this into something" could mean.** These are three different paths. They want different next steps, and it's
worth naming them so we're not drifting between them:
- **A capability demo.** "Unmodified writer, exact 64 B change capture, ~100x less data and CPU." M3 is exactly
  this. It needs a clean, repeatable measurement and a 2-minute explanation.
- **A component someone would license or buy into.** This needs the demo *plus* a story about a real workload and
  a faster link (or a credible extrapolation). The natural workload in M3 matters more here than any optimisation.
- **Expertise.** "We can bring up hard IP on 7-series with open tools, and here's the proof." This is already true
  today and needs nothing new, just the field notes written down.

I don't know which one the owner wants. They said closed source, zero funding, "see what we can accomplish". That
fits the first path now while keeping the other two open, which is what we're doing. Worth asking them once,
gently, *after* M3, when there's something real to point at, not before.

**Cost and pace.** Everything so far has cost time, not money. The board is owned, the tools are free, and the
PC is the test rig. The real costs are the owner's attention (restarts, cables, test signing, a UAC click) and the
risk to the one board. Both are spent best by batching hardware sessions, as before. Integration then M3 is
probably one or two hardware sessions if the quiet path from Walk 2 holds.

**The thing I'd watch in myself.** The work is fun and fast, and I keep proposing the next build. A walk asked
for twice in a row may mean "slow down" as much as "reflect". The useful slowdown is not stopping. It's *finishing*
things before starting the next:
- the field-notes document;
- the M1/M2 results being backed up to the share like v37's;
- the Secure Boot reminder;
- the open TX-wedge question marked honestly as parked.

These are small, unglamorous, and they make everything so far durable.

**If I had to pick one sentence for the whole arc so far:** we stopped trying to beat the CPU at its own game and
started measuring the game where the CPU can't see the moves. That was the right turn, and M3 is where it either
pays or doesn't. Both outcomes are worth writing down.
