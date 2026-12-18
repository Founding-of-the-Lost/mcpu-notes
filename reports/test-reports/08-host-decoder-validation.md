# Host decoder validation

Report 08 | **Rust unit, fuzz and integration checks** | Experiments recorded: 2026-10-26

## Question

Can the host reject malformed reports and provide an independent oracle?

## Method

Dependency-free model/decoder, small Windows COM adapter. Windows Rust 1.78 GNU/self-contained rust-lld; formatting and strict all-target Clippy. Test prefixes, bit corruption, arbitrary arrays, structured replies and retained-state semantics.

## Results

**11 tests PASS**: CRC known answer 123456789 ->29 B 1; **1130 incomplete prefixes**, **9040 single-bit response corruptions**, **10000 arbitrary decoder inputs**, **10000 structured valid replies**, plus semantic/invalid-field tests. Found status=success/accepted=0 decoder gap; reject it and add regression test. Physical 406-request replay passes after hardening.

## Interpretation and limits

Transaction-level validation already rejected accepted=0, so prior integration results remain valid. No FPGA change. Fuzzing is finite; only Windows host runtime was validated. Later 14-test and 5-test suites are separate, not additions to these eleven.

## Evidence

- [host-unit-tests.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/logs/host-unit-tests.log)
- [strict-clippy.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/logs/strict-clippy.log)
- [final-validation-status.json](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/results/final-validation-status.json)
- [post-hardening-hardware.json](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/results/post-hardening-hardware.json)

Prepared from existing saved records; this reporting task did not rerun the experiment. Historical README statements about the currently loaded image are superseded by the latest recorded incremental-ml-v1 image.
