# Synthetic counter demonstration

Report 02 | **Simulation and physical FPGA counters** | Experiments recorded: 2026-10-26

## Question

Does the board produce the predicted logical-publication counts?

## Method

Synthetic eight-lane source cycles over 32 addresses, shift 10. Each run accepts 65,536 batches / 524,288 values. VIO-stub and UART wrappers are simulated; physical UART replies validate metadata, checksum and counters.

## Results

| Mode | Input values | Publications | Input / published |
| --- | --- | --- | --- |
| Bypass | 524288 | 524288 | 1 x |
| Filtering | 524288 | 512 | 1024 x |
| Zero mask | 524288 | 256 | 2048 x |

All physical counters match. Zero-mask publications are the 256 initial observations. Physical bitstream SHA256: `b2b23e593b9dbb16639e1a9f0163ed6629da300779b1853614066d527b9f635b`.

## Interpretation and limits

Only counters returned, not application payload. 1024 x describes logical-publication reduction, not CPU speed or energy. The source is deliberately correlated. Nominal 50 MHz was not independently calibrated. Volatile configuration only. Original VIO synthesis was license-blocked; a UART/openXC7 build supplied the physical result.

## Evidence

- [hardware-results.json](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/artifacts/hardware-results.json)
- [simulation_top.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/logs/simulation_top.log)
- [simulation_uart.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/logs/simulation_uart.log)
- [program_uart.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/logs/program_uart.log)
- [OPENXC7.md](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/OPENXC7.md)

Prepared from existing saved records; this reporting task did not rerun the experiment. Historical README statements about the currently loaded image are superseded by the latest recorded incremental-ml-v1 image.
