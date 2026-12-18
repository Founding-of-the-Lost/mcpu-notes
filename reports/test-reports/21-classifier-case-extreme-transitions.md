# Classifier case - Extreme transitions

Report 21 | **Physical FPGA, three repeats per mode** | Experiments recorded: 2026-10-26

## Question

How does this specific temporal pattern affect retained-state inference?

## Method

Four unscored frames: zero, all 16, zero, all 16.

## Results

| Measurement | Ordinary | Incremental |
| --- | --- | --- |
| Frames | 4 | 4 |
| Cycles | 11116 | 15264 |
| Internal ms at nominal 50 MHz | 0.22232 | 0.30528 |
| Layer 1 MACs | 4096 | 6144 |
| Layer 2 MACs | 860 | 950 |

Cycle ratio **0.728249 x**. All six physical runs agree; zero teacher errors and matching fingerprints.

## Interpretation and limits

Incremental is slower: ordinary skips zero pixel operands; returning to zero requires subtraction. Exercises bias-only initial frame and large signed deltas. Internal inference only, not total wall time. Subset of report 16, not additional runs.

## Evidence

- [physical-summary.json](../incremental-ml-v1/artifacts/physical-summary.json)
- [physical-tests.log](../incremental-ml-v1/logs/physical-tests.log)
- [scenarios.json](../incremental-ml-v1/model/scenarios.json)
- [train_export.py](../incremental-ml-v1/tools/train_export.py)

Prepared from existing saved records; this reporting task did not rerun the experiment. Historical README statements about the currently loaded image are superseded by the latest recorded incremental-ml-v1 image.
