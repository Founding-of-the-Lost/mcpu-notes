# UART timing and dual-simulator checks

Report 07 | **Digital waveform and RTL simulation** | Experiments recorded: 2026-10-26

## Question

Does serial transport work across byte values, modeled baud mismatch and phases?

## Method

All 256 bytes at peer divisors 425/434/443, four clock-edge-anchored start phases each; false-start/bad-stop rejection and recovery. Independently sample TX waveforms. Replay the streaming scoreboard with Icarus Verilog and Vivado XSim 2025.2.

## Results

**3073 valid RX frames** = 3072 byte/divisor/phase combinations + recovery. **256 TX byte waveforms** verified. Approximately +/-2.1% modeled baud mismatch around divisor 434. Both simulators pass the same **60-request / 13047-word** suite, not 120 different cases.

## Interpretation and limits

Initial timing test used accumulated relative delays, which did not guarantee absolute phases. Corrected and rerun; initial log preserved separately. These ideal digital tests do not qualify analog noise, real oscillator corners, temperature or CDC reliability.

## Evidence

- [uart-timing.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/logs/uart-timing.log)
- [uart-timing-initial-relative-phases.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/logs/uart-timing-initial-relative-phases.log)
- [tb_uart_timing.sv](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/tb_uart_timing.sv)
- [audit_xsim.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/logs/audit_xsim.log)
- [simulation.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/logs/simulation.log)

Prepared from existing saved records; this reporting task did not rerun the experiment. Historical README statements about the currently loaded image are superseded by the latest recorded incremental-ml-v1 image.
