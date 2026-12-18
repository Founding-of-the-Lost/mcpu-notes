# Classifier checker fault detection

Report 15 | **Fault injection in RTL simulation** | Experiments recorded: 2026-10-26

## Question

Will the teacher checker detect wrong weights or reference states?

## Method

Clean ordinary trial, then separately flip one teacher accumulator bit, a weight bit attached to a nonzero pixel, and a teacher class bit. Restore each. End clean incremental. Testbench-only hierarchical mutations.

## Results

Five trials PASS: clean errors 0; corrupt accumulator errors 1; corrupt weight errors 1; corrupt class errors 1; restored incremental errors 0. Log ends ALL_FAULT_TESTS_PASS.

## Interpretation and limits

Not physical bit flips, radiation tests or exhaustive checker proof. These differ from formal bank mutants and onchip-v3 physical fault mode. Detects selected defects, not every conceivable fault.

## Evidence

- [fault-simulation.log](../incremental-ml-v1/logs/fault-simulation.log)
- [tb_faults.sv](../incremental-ml-v1/tests/tb_faults.sv)
- [ml_engine.v](../incremental-ml-v1/rtl/ml_engine.v)

Prepared from existing saved records; this reporting task did not rerun the experiment. Historical README statements about the currently loaded image are superseded by the latest recorded incremental-ml-v1 image.
