# Classifier RTL and UART integration

Report 14 | **RTL simulation** | Experiments recorded: 2026-10-26

## Question

Does hardware reproduce the verified arithmetic and correct reports?

## Method

Same serialized neural MAC for both modes. Embedded images/weights/teacher ROMs. Per-frame teacher checking outside compute counter. Full replay covers five sequences/both modes. Separate actual UART wire simulation checks pixel-change summaries and CRC.

## Results

**10 scenario/mode runs PASS**,2705 frames/mode. Every sum, hidden value, score and class agrees. UART ordinary pixel changes:1028276 cycles, CRC 92 F 7; incremental 191984 cycles, CRCABB 4. Final complete replay rerun after changing synthesis-unsupported port initialization syntax.

## Interpretation and limits

Digital simulation, distinct from physical report 16. Independent Rust golden checking and deliberate faults strengthen evidence. Diagnostic UART is not a camera input or runtime-programmable graph.

## Evidence

- [simulation.log](../incremental-ml-v1/logs/simulation.log)
- [transport-simulation.log](../incremental-ml-v1/logs/transport-simulation.log)
- [tb_ml.sv](../incremental-ml-v1/tests/tb_ml.sv)
- [tb_transport.sv](../incremental-ml-v1/tests/tb_transport.sv)
- [ml_engine.v](../incremental-ml-v1/rtl/ml_engine.v)
- [ml_top.v](../incremental-ml-v1/rtl/ml_top.v)

Prepared from existing saved records; this reporting task did not rerun the experiment. Historical README statements about the currently loaded image are superseded by the latest recorded incremental-ml-v1 image.
