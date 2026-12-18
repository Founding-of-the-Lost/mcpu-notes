# Classifier physical FPGA campaign

Report 16 | **Physical exact-state and cycle measurements** | Experiments recorded: 2026-10-26

## Question

Does trained inference work on silicon, and when does retaining state save cycles?

## Method

Five scenarios x 2 modes x 3 repetitions, reversing order on the middle repetition. On-chip images/weights/teacher data. Host waits 500 ms before querying, beyond longest expected~119 ms run. Checks command, sequence, CRC, counts, cycles, fingerprint, zero errors, stable query and ignored unknown command.

## Results

**30/30 runs PASS;16230 frame inferences;zero internal mismatches**. Each frame checks 32 raw sums,32 activations,10 scores andclass. All counters match checked simulation. Unique held-out accuracy 1722/1797=95.83%. [All30 runs](classifier-runs.csv). Bitstream SHA256: `bae6c423cb7edb3eed4ccdeeeea22c3da1ce4dafe63449a75039703011045f35`. Vivado startup HIGH.

| Sequence | Frames/run | Ordinary cycles | Incremental cycles | Ratio |
| --- | --- | --- | --- | --- |
| heldout-independent | 1797 | 5178301 | 5810357 | 0.891219 x |
| identical-repeat | 128 | 20654 | 20622 | 1.001552 x |
| single-pixel-changes | 256 | 1028276 | 191984 | 5.356051 x |
| progressive-drawing | 520 | 495444 | 245224 | 2.020373 x |
| extreme-transitions | 4 | 11116 | 15264 | 0.728249 x |

## Interpretation and limits

Repetitions are not independent accuracy samples. Cycles include fetch/detection, ordinary per-frame initialization, MACs, quantization, argmax; exclude scenario initialization, teacher checks, UART. Same MAC baseline already skips zero operands/caches identical frames. Not PC/ESP 32/GPU comparison. Fixed-ROM model, no live camera, external DDR 3 or PCIe; small datapath does not saturate compute.

## Evidence

- [physical-tests.log](../incremental-ml-v1/logs/physical-tests.log)
- [physical-summary.json](../incremental-ml-v1/artifacts/physical-summary.json)
- [VERIFIED.json](../incremental-ml-v1/artifacts/VERIFIED.json)
- [program.log](../incremental-ml-v1/logs/program.log)
- [hardware.rs](../incremental-ml-v1/host/src/hardware.rs)

Prepared from existing saved records; this reporting task did not rerun the experiment. Historical README statements about the currently loaded image are superseded by the latest recorded incremental-ml-v1 image.
