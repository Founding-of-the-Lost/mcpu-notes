# Classifier case - Identical image repetition

Report 18 | **Physical FPGA, three repeats per mode** | Experiments recorded: 2026-10-26

## Question

How does this specific temporal pattern affect retained-state inference?

## Method

Repeat first held-out image 128 times, retaining its real label.

## Results

| Measurement | Ordinary | Incremental |
| --- | --- | --- |
| Frames | 128 | 128 |
| Cycles | 20654 | 20622 |
| Internal ms at nominal 50 MHz | 0.41308 | 0.41244 |
| Layer 1 MACs | 1120 | 1120 |
| Layer 2 MACs | 230 | 230 |

Cycle ratio **1.001552 x**. All six physical runs agree; zero teacher errors and matching fingerprints.

## Interpretation and limits

Both modes cache unchanged frames:127 hits/mode.32 cycle difference is one initial ordinary reset, not meaningful sustained gain.128 correct repeats are one unique image. Internal inference only, not total wall time. Subset of report 16, not additional runs.

## Evidence

- [physical-summary.json](../incremental-ml-v1/artifacts/physical-summary.json)
- [physical-tests.log](../incremental-ml-v1/logs/physical-tests.log)
- [scenarios.json](../incremental-ml-v1/model/scenarios.json)
- [train_export.py](../incremental-ml-v1/tools/train_export.py)

Prepared from existing saved records; this reporting task did not rerun the experiment. Historical README statements about the currently loaded image are superseded by the latest recorded incremental-ml-v1 image.
