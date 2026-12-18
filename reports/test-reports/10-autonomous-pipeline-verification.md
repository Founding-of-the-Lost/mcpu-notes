# Autonomous pipeline verification

Report 10 | **RTL, host-model and bank formal checks** | Experiments recorded: 2026-10-26

## Question

Can pipeline results and cycle predictions be checked independently?

## Method

Internal source -> bank -> cached serial worker. Both modes share source, worker, kernel, cache and result map. Host predicts counts, cycles and fingerprint. A separate checker derives expected final values directly from the source formula and visits 256 cells.

## Results

**11 UART-driven RTL fixtures PASS**, exact cycles/work/map, stable query, bad-CRC rejection and expected result fault. **14 Rust tests PASS**, formatting/strict Clippy. Filtered recurrence matches an independent literal queue/worker scheduler on **440 small configurations**. Optimized bank receives fresh formal base/induction/five-cover passes.

## Interpretation and limits

Only bank formally proven; controller/worker/checker have simulation and physical evidence. Toy kernel is repeated rotate/add/XOR, not an instruction-accurate CPU or SLAM. Baseline already avoids expensive unchanged-value recomputation.

## Evidence

- [simulation.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/logs/simulation.log)
- [tb_onchip.sv](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/tb_onchip.sv)
- [onchip.rs](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/host/src/onchip.rs)
- [induction.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/formal/induction.log)
- [README.md](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/README.md)

Prepared from existing saved records; this reporting task did not rerun the experiment. Historical README statements about the currently loaded image are superseded by the latest recorded incremental-ml-v1 image.
