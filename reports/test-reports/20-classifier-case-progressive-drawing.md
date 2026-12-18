# Classifier case - Progressive drawing

Report 20 | **Physical FPGA, three repeats per mode** | Experiments recorded: 2026-10-26

## Question

How does this specific temporal pattern affect retained-state inference?

## Method

Eight images, each zero frame then 64 pixel reveals:520 unscored frames.

## Results

| Measurement | Ordinary | Incremental |
| --- | --- | --- |
| Frames | 520 | 520 |
| Cycles | 495444 | 245224 |
| Internal ms at nominal 50 MHz | 9.90888 | 4.90448 |
| Layer 1 MACs | 133600 | 15232 |
| Layer 2 MACs | 56760 | 54210 |

Cycle ratio **2.020373 x**. All six physical runs agree; zero teacher errors and matching fingerprints.

## Interpretation and limits

Zero-to-zero reveals yield 258 cache hits in both modes. Deliberately incremental construction, not measured human drawing or video. No intermediate classification-accuracy claim. Internal inference only, not total wall time. Subset of report 16, not additional runs.

## Evidence

- [physical-summary.json](../incremental-ml-v1/artifacts/physical-summary.json)
- [physical-tests.log](../incremental-ml-v1/logs/physical-tests.log)
- [scenarios.json](../incremental-ml-v1/model/scenarios.json)
- [train_export.py](../incremental-ml-v1/tools/train_export.py)

Prepared from existing saved records; this reporting task did not rerun the experiment. Historical README statements about the currently loaded image are superseded by the latest recorded incremental-ml-v1 image.
