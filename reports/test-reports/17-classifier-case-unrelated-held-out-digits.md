# Classifier case - Unrelated held-out digits

Report 17 | **Physical FPGA, three repeats per mode** | Experiments recorded: 2026-10-26

## Question

How does this specific temporal pattern affect retained-state inference?

## Method

Successive official test images; dense-change control and accuracy case.

## Results

| Measurement | Ordinary | Incremental |
| --- | --- | --- |
| Frames | 1797 | 1797 |
| Cycles | 5178301 | 5810357 |
| Internal ms at nominal 50 MHz | 103.56602 | 116.20714 |
| Layer 1 MACs | 1879552 | 2170432 |
| Layer 2 MACs | 439150 | 493050 |

Cycle ratio **0.891219 x**. All six physical runs agree; zero teacher errors and matching fingerprints.

## Interpretation and limits

Incremental is 12.2% slower: changing a nonzero pixel to zero needs subtraction, while ordinary can skip zero pixels. Disproves universal benefit. Accuracy 1722/1797 both modes. Internal inference only, not total wall time. Subset of report 16, not additional runs.

## Evidence

- [physical-summary.json](../incremental-ml-v1/artifacts/physical-summary.json)
- [physical-tests.log](../incremental-ml-v1/logs/physical-tests.log)
- [scenarios.json](../incremental-ml-v1/model/scenarios.json)
- [train_export.py](../incremental-ml-v1/tools/train_export.py)

Prepared from existing saved records; this reporting task did not rerun the experiment. Historical README statements about the currently loaded image are superseded by the latest recorded incremental-ml-v1 image.
