# Exact incremental classifier reference

Report 13 | **Independent Rust verification and tests** | Experiments recorded: 2026-10-26

## Question

Do delta updates preserve full-inference arithmetic through nonlinear quantization?

## Method

Retain unrounded layer 1 sums and previous pixels. Apply all pixel deltas, quantize hidden values, then propagate hidden-activation deltas. Rust scalar loops independently check NumPy-exported goldens. Ordinary reference skips zero operands and caches identical frames.

## Results

All **2705 frames** match both modes and goldens for every accumulator, activation, score and class. **Five Rust tests PASS**: clipping/negative deltas/cache transitions; zero initial frame with bias; class ties;4096 dense transitions; CRC known vector. Formatting and strict Clippy PASS.

## Interpretation and limits

Exactness requires unrounded sums and correct barrier/rounding order. Fixed model/bounded inputs, not arbitrary dependency invalidation.4096 host stress transitions are not extra physical frames. Only Windows host runtime validated.

## Evidence

- [rust-reference.log](../incremental-ml-v1/logs/rust-reference.log)
- [rust-tests.log](../incremental-ml-v1/logs/rust-tests.log)
- [clippy.log](../incremental-ml-v1/logs/clippy.log)
- [main.rs](../incremental-ml-v1/host/src/main.rs)
- [config.vh](../incremental-ml-v1/model/config.vh)

Prepared from existing saved records; this reporting task did not rerun the experiment. Historical README statements about the currently loaded image are superseded by the latest recorded incremental-ml-v1 image.
