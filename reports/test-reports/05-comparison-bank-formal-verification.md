# Comparison-bank formal verification

Report 05 | **Formal RTL proof** | Experiments recorded: 2026-10-26

## Question

Do state and handshake invariants hold beyond finite traces?

## Method

Actual eight-lane / 32-address / 32-bit bank with audit-only ghost history and assertions. Symbolic arbitrary monitored address, all lanes; no reduced dimensions or input assumptions. Arbitrary data, masks, valid, ready, reset and bypass. Synchronous two-state semantics and specified initialization. Yosys 0.63+173; Z 3 4.15.5.

## Results

Base cases 0..2 PASS. Temporal induction succeeds at step 2. Five covers PASS: publication, suppression, stall, simultaneous consume/produce, reset with pending event. Invariants cover masked history updates, reset validity, first publication, lane bitmap, data/address and blocked-output stability. Timing-optimized onchip-v3 bank receives fresh passing base/induction/five-cover checks.

## Interpretation and limits

Proof covers bank RTL only, not UART/controller, netlist, silicon, metastability, energy, arbitrary graphs or SLAM. Initial deep bounded exploration was terminated; direct SAT induction timed out after 90 s. Those are failed proof strategies, not passes or DUT counterexamples. Final SMT induction succeeded.

## Evidence

- [base.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/formal/base.log)
- [smt-induction.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/formal/smt-induction.log)
- [cover.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/formal/cover.log)
- [properties.vh](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/formal/properties.vh)
- [direct-sat-timeout.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/formal/direct-sat-timeout.log)
- [base.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/formal/base.log)
- [induction.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/formal/induction.log)
- [cover.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/formal/cover.log)

Prepared from existing saved records; this reporting task did not rerun the experiment. Historical README statements about the currently loaded image are superseded by the latest recorded incremental-ml-v1 image.
