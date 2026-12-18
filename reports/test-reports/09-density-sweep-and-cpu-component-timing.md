# Density sweep and CPU component timing

Report 09 | **Physical filtering and cached CPU microbenchmarks** | Experiments recorded: 2026-10-26

## Question

How do output size and downstream work vary with density?

## Method

Five physically supplied datasets, each 2048 eight-lane updates / 16384 values. Check actual returned payload. CPU reference skips unchanged rows; prepared consumer gets verified event data. Equal order-dependent digests. Eight alternating trials/path, each >=50 ms, timer overhead amortized across 32 iterations. RAM/cache resident; allocation, transport and preparation excluded.

## Results

| Case | Outputs | Reference ns | Prepared ns | Ratio | UART s |
| --- | --- | --- | --- | --- | --- |
| unchanged | 256 | 2991.01 | 372.08 | 8.039 | 6.197702 |
| rare | 264 | 3024.48 | 383.92 | 7.878 | 6.20146 |
| sparse | 504 | 3133.67 | 719.18 | 4.357 | 6.29082 |
| mixed | 2272 | 4160.08 | 3297.65 | 1.262 | 6.965247 |
| dense | 16384 | 24280.53 | 23725.53 | 1.023 | 12.323528 |

Earlier 8192-update sparse trace: 10442.79/407.41 ns =25.632 x; hardening replay 10424.37/407.16 ns =25.603 x. Different trace length changes first-publication overhead. Grid totals 320 physical requests.

## Interpretation and limits

Ratios compare small CPU components after preparation, not total FPGA acceleration. UART takes seconds versus microseconds for direct cached CPU work. Dense timing ranges overlap;1.023 x is not convincing superiority. Dense responses expand to 72320 bytes versus 68416 request bytes. CPU affinity/frequency not locked; min/max timings retained. No measured energy or real SLAM benchmark.

## Evidence

- [density-grid.json](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/results/density-grid.json)
- [density-grid.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/logs/density-grid.log)
- [hardware-results.json](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/artifacts/hardware-results.json)
- [post-hardening-hardware.json](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/results/post-hardening-hardware.json)

Prepared from existing saved records; this reporting task did not rerun the experiment. Historical README statements about the currently loaded image are superseded by the latest recorded incremental-ml-v1 image.
