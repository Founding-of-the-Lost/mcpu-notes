# Full-data streaming validation

Report 03 | **Physical FPGA and RTL simulation** | Experiments recorded: 2026-10-26

## Question

Are actual changed addresses, lanes and 32-bit payload values returned correctly?

## Method

CRC16-protected stop-and-wait requests contain 1..32 eight-lane updates, mask/reset/bypass controls. Rust independently checks every returned event and absence of suppressed events. Includes seeded random updates, reversals, high bits, repeated addresses, malformed packets and delayed host reads.

## Results

Initial physical suite: **406 requests / 100,848 input lane values**, 425,541 request bytes, 46,063 response bytes, 41.650955 s. Includes 4,096 seeded random updates. RTL scoreboard: **60 requests / 13,047 returned words**, PASS. Sparse trace: 65,536 inputs -> 263 output values (249.19 x value reduction), **24.518989 s** UART time. Bitstream SHA256: `fc0f3a16b712f5b2652bb6bc072ed48f02a43ab1a1175d9d8376a9761489298f`.

## Interpretation and limits

Payload correctness is demonstrated. UART-assisted processing was much slower than direct cached PC processing. Delayed reading tests host buffering, not RTS/CTS or core backpressure. CRC is not authentication. These 406 requests are already included in the later 7,138-request total.

## Evidence

- [hardware-results.json](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/artifacts/hardware-results.json)
- [hardware-tests.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/logs/hardware-tests.log)
- [simulation.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/logs/simulation.log)
- [README.md](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/README.md)

Prepared from existing saved records; this reporting task did not rerun the experiment. Historical README statements about the currently loaded image are superseded by the latest recorded incremental-ml-v1 image.
