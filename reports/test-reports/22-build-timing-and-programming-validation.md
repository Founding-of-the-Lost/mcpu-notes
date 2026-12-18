# Build timing and programming validation

Report 22 | **Implementation checks and physical startup** | Experiments recorded: 2026-10-26

## Question

Were only passing implementations loaded, and what failed along the way?

## Method

Keep constraints, timing JSON, logs and hashes. Clock G22; UART B20/C22; LVCMOS33. Vendor lists a -2 grade; the -1 database is used conservatively at 50 MHz. Exact revision schematic and oscillator calibration unavailable.

## Results

Vivado synthesis license blocked original VIO design; WSL/openXC7 enabled UART alternative. Stream-v 2 estimate 65.99 MHz. First onchip-v3 route **43.69 MHz FAIL**, never loaded. Remove comparison-driven wide register enable; preserve handshake; final **52.82 MHz PASS**. Classifier **94.89 MHz estimate**, hardware tested at**50 MHz**. Classifier: 4,411 cells, 2 DSP48E1, 193 RAMB18E1, 50 RAMB36E1; most memory holds test/teacher data. Bitread parses images; JTAG startup HIGH. Volatile programming only, flash unchanged.

## Interpretation and limits

nextpnr may exit 0 despite timing failure; scripts require achieved>= constraint in JSON before assembly. Estimates are not measured maximum silicon frequency. No timing-fail overrides. Classifier port initializers required synthesis-compatible initial block. Tool pins: Yosys `66306a8ca`, nextpnr `0eae9fb`, prjxray-db a8fd3f462b6af16775babe5f938d257fc7e2a097, metadata `0acd2cf0361009c24efee6af9851a92ae9afc0e7`. Not compute-capacity saturation or electrical-corner qualification.

## Evidence

- [synthesis-license-failure.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/logs/synthesis-license-failure.log)
- [routing.json](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/artifacts/routing.json)
- [first-route-failed.json](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/logs/first-route-failed.json)
- [routing.json](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/artifacts/routing.json)
- [README.md](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/README.md)
- [routing.json](../incremental-ml-v1/artifacts/routing.json)
- [synthesis.log](../incremental-ml-v1/logs/synthesis.log)
- [build.log](../incremental-ml-v1/logs/build.log)
- [bitread.log](../incremental-ml-v1/logs/bitread.log)
- [program.log](../incremental-ml-v1/logs/program.log)
- [build.sh](../incremental-ml-v1/build.sh)

Prepared from existing saved records; this reporting task did not rerun the experiment. Historical README statements about the currently loaded image are superseded by the latest recorded incremental-ml-v1 image.
