# MCPU papers and supporting test reports

**The two research manuscripts are available here: [Research papers](Research-Papers.md).** Each has a separate PDF, HTML and Markdown version. The original 23 reports below remain supporting records.

Prepared 2026-10-26 from saved evidence. These are engineering reports, not peer-reviewed papers. No new benchmarks were run to prepare this collection.

Open [All reports, printable HTML](All-Reports.html) for the complete collection. Individual Markdown and HTML reports and raw numerical CSV tables are included. Open the **[complete printable PDF](All-Reports.pdf)** for the finished paper collection.

## Findings and scope

Retained-state filtering works in the tested comparison bank. Sparse synthetic pipelines can avoid downstream inspections. Exact incremental neural inference is feasible and workload-dependent: dense cases can tie or lose. UART streaming does not accelerate the tested RAM-resident PC workload. No energy advantage, external-memory scaling, GPIO bottleneck, large-model training, general SLAM correctness or complete dynamic-framework benefit has been established.

## Reports

| No. | Report | Evidence |
| --- | --- | --- |
| 1 | [Comparison-bank functional simulation](01-comparison-bank-functional-simulation.md) | RTL simulation |
| 2 | [Synthetic counter demonstration](02-synthetic-counter-demonstration.md) | Simulation and physical FPGA counters |
| 3 | [Full-data streaming validation](03-full-data-streaming-validation.md) | Physical FPGA and RTL simulation |
| 4 | [Extended physical protocol audit](04-extended-physical-protocol-audit.md) | Physical robustness and state-preservation checks |
| 5 | [Comparison-bank formal verification](05-comparison-bank-formal-verification.md) | Formal RTL proof |
| 6 | [Formal mutation sensitivity](06-formal-mutation-sensitivity.md) | Intentional RTL defects |
| 7 | [UART timing and dual-simulator checks](07-uart-timing-and-dual-simulator-checks.md) | Digital waveform and RTL simulation |
| 8 | [Host decoder validation](08-host-decoder-validation.md) | Rust unit, fuzz and integration checks |
| 9 | [Density sweep and CPU component timing](09-density-sweep-and-cpu-component-timing.md) | Physical filtering and cached CPU microbenchmarks |
| 10 | [Autonomous pipeline verification](10-autonomous-pipeline-verification.md) | RTL, host-model and bank formal checks |
| 11 | [Autonomous physical pipeline benchmark](11-autonomous-physical-pipeline-benchmark.md) | Physical FPGA cycle and result measurements |
| 12 | [Classifier training and quantization](12-classifier-training-and-quantization.md) | Offline CPU training and held-out evaluation |
| 13 | [Exact incremental classifier reference](13-exact-incremental-classifier-reference.md) | Independent Rust verification and tests |
| 14 | [Classifier RTL and UART integration](14-classifier-rtl-and-uart-integration.md) | RTL simulation |
| 15 | [Classifier checker fault detection](15-classifier-checker-fault-detection.md) | Fault injection in RTL simulation |
| 16 | [Classifier physical FPGA campaign](16-classifier-physical-fpga-campaign.md) | Physical exact-state and cycle measurements |
| 17 | [Classifier case - Unrelated held-out digits](17-classifier-case-unrelated-held-out-digits.md) | Physical FPGA, three repeats per mode |
| 18 | [Classifier case - Identical image repetition](18-classifier-case-identical-image-repetition.md) | Physical FPGA, three repeats per mode |
| 19 | [Classifier case - Single-pixel changes](19-classifier-case-single-pixel-changes.md) | Physical FPGA, three repeats per mode |
| 20 | [Classifier case - Progressive drawing](20-classifier-case-progressive-drawing.md) | Physical FPGA, three repeats per mode |
| 21 | [Classifier case - Extreme transitions](21-classifier-case-extreme-transitions.md) | Physical FPGA, three repeats per mode |
| 22 | [Build timing and programming validation](22-build-timing-and-programming-validation.md) | Implementation checks and physical startup |
| 23 | [Backup and artifact integrity checks](23-backup-and-artifact-integrity-checks.md) | File-hash verification |

## Totals and repeated tests

Streaming: 7138 requests already includes initial 406, extended 6006, density 320 and replay 406. Coverage rows overlap. Autonomous:42 runs includes two expected faults; final clean restoration separate. Classifier:30 runs includes all five per-sequence reports; do not add those again. Repeated frames are not independent accuracy examples. Formal mutants, simulated faults and physical fault modes are different evidence categories.

## Supporting data

- [42 autonomous board runs](onchip-runs.csv)
- [30 classifier board runs](classifier-runs.csv)
- [Five density measurements](density-grid.csv)
- [Evidence SHA256 manifest](Evidence-Manifest.csv)
- [Coverage manifest](Coverage.json)

Evidence links are relative to Papers and refer to the preserved backup or incremental-ml-v1. Original logs and experiment sources remain unchanged. Historical loaded-image status in old READMEs is superseded by the latest incremental-ml-v1 image.
