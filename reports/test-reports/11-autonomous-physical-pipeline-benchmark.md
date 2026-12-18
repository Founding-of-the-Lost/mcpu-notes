# Autonomous physical pipeline benchmark

Report 11 | **Physical FPGA cycle and result measurements** | Experiments recorded: 2026-10-26

## Question

Can prefiltering save cycles when the downstream worker already caches useful work?

## Method

Same cached worker with front-bank bypass or filtering. Timed interval includes source stalls and pipeline drain; excludes setup, final verification and UART. Inputs generated internally. Host verifies all counters and independent final-map fingerprint.

## Results

**42 runs =40 normal /20 matched pairs +2 deliberate faults**. **791810560 logical values,1861424563 timed cycles**. Normal runs zero errors; each cell 0 bit flip exactly one expected error.256 final cells checked/run =10752 checks. Separate final clean sparse run passes, excluded from totals.

| Pattern;8388608 values | Baseline cycles | Filtered cycles | Ratio | Baseline jobs | Filtered jobs |
| --- | --- | --- | --- | --- | --- |
| Dense | 85983234 | 85983234 | 1.000000 x | 8388608 | 8388608 |
| Half | 52429826 | 44041474 | 1.190465 x | 4194432 | 4194432 |
| About 1/16 | 23070594 | 6293890 | 3.665554 x | 524528 | 524528 |
| About 1/1024 | 18941946 | 1051088 | 18.021275 x | 8447 | 8447 |
| Unchanged after initialization | 18876418 | 1051088 | 17.958932 x | 256 | 256 |

Long sparse:134217728 values,303040506/16779728 cycles =**18.059918 x**,131327 jobs both. Dense control 33554432 values:343932930 cycles both. [All42 runs](onchip-runs.csv). Bitstream SHA256: `19a1f4d631947c272b2ae38289f8483cf2d4d3533dab2dd4960a2baf7fb427d6`.

## Interpretation and limits

Gains avoid downstream inspections/backpressure, not useful kernel jobs. Synthetic inputs do not measure SRAM/disk/GPIO/PCIe. Nominal 50 MHz not independently calibrated. Fault runs are expected detector successes. Initial printed JSON omitted seeds; checker validated them and saved per-case manifest preserves them. No energy or optimized-CPU superiority claim.

## Evidence

- [hardware-results.json](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/artifacts/hardware-results.json)
- [paired-results.json](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/artifacts/paired-results.json)
- [cases.jsonl](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/artifacts/cases.jsonl)
- [hardware-onchip.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/logs/hardware-onchip.log)
- [hardware-final-clean.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/logs/hardware-final-clean.log)
- [README.md](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/README.md)

Prepared from existing saved records; this reporting task did not rerun the experiment. Historical README statements about the currently loaded image are superseded by the latest recorded incremental-ml-v1 image.
