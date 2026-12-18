# Classifier case - Single-pixel changes

Report 19 | **Physical FPGA, three repeats per mode** | Experiments recorded: 2026-10-26

## Question

How does this specific temporal pattern affect retained-state inference?

## Method

Initial image plus 255 deterministic single-pixel modifications:256 unscored synthetic frames.

## Results

| Measurement | Ordinary | Incremental |
| --- | --- | --- |
| Frames | 256 | 256 |
| Cycles | 1028276 | 191984 |
| Internal ms at nominal 50 MHz | 20.56552 | 3.83968 |
| Layer 1 MACs | 414560 | 9120 |
| Layer 2 MACs | 61050 | 52440 |

Cycle ratio **5.356051 x**. All six physical runs agree; zero teacher errors and matching fingerprints.

## Interpretation and limits

Layer 1 MACs fall 414560->9120; layer 2 only 61050->52440 because one pixel can affect many neurons. Cycle benefit is smaller than layer 1 arithmetic reduction. Not natural-video evidence. Internal inference only, not total wall time. Subset of report 16, not additional runs.

## Evidence

- [physical-summary.json](../incremental-ml-v1/artifacts/physical-summary.json)
- [physical-tests.log](../incremental-ml-v1/logs/physical-tests.log)
- [scenarios.json](../incremental-ml-v1/model/scenarios.json)
- [train_export.py](../incremental-ml-v1/tools/train_export.py)

Prepared from existing saved records; this reporting task did not rerun the experiment. Historical README statements about the currently loaded image are superseded by the latest recorded incremental-ml-v1 image.
