# Comparison-bank functional simulation

Report 01 | **RTL simulation** | Experiments recorded: 2026-10-26

## Question

Can retained-state comparison publish relevant values while respecting reset and backpressure?

## Method

Eight parallel 32-bit lanes, 32 locations per lane: 256 values / 1 KiB. Masked comparison against the previous accepted observation. First observations publish even under mask zero. A scoreboard exercises stalls, bubbles, bypass, masks, resets and repeated values.

## Results

PASS: **6,000 cycles, 2,558 accepted inputs, 2,548 event batches**. These are the counters recorded by the testbench, not a throughput estimate.

## Interpretation and limits

Finite digital simulation, not physical timing or application benefit. Suppressed observations still update history. Reset invalidates history and discards pending events. Changing a mask does not replay hidden fields; reset is needed when the caller requires republication.

## Evidence

- [tb.v](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/tb.v)
- [mcpu_bank.v](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/mcpu_bank.v)
- [simulation.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/logs/simulation.log)

Prepared from existing saved records; this reporting task did not rerun the experiment. Historical README statements about the currently loaded image are superseded by the latest recorded incremental-ml-v1 image.
