# Formal mutation sensitivity

Report 06 | **Intentional RTL defects** | Experiments recorded: 2026-10-26

## Question

Can the properties detect representative broken banks?

## Method

Five audit-only mutant copies must produce actual assertion counterexamples; compiler failures and timeouts do not count. None was loaded into hardware.

## Results

| Defect | Result | Recorded seconds |
| --- | --- | --- |
| Remove first publication | Counterexample | 4 |
| Do not update masked history | Counterexample | 13 |
| Overwrite stalled output | Counterexample | 13 |
| Ignore bit 31 | Counterexample | 19 |
| Ignore reset | Counterexample | 1 |

## Interpretation and limits

All five defects detected. This checks these bug classes, not every possible implementation error. These formal faults differ from physical onchip-v3 result corruption and simulated classifier faults.

## Evidence

- [mutation-results.json](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/results/mutation-results.json)
- [REPORT.md](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/REPORT.md)
- [result.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/formal/mutations/first_publication/result.log)
- [result.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/formal/mutations/masked_history/result.log)
- [result.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/formal/mutations/stall_overwrite/result.log)
- [result.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/formal/mutations/ignored_high_bit/result.log)
- [result.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/formal/mutations/ignored_reset/result.log)

Prepared from existing saved records; this reporting task did not rerun the experiment. Historical README statements about the currently loaded image are superseded by the latest recorded incremental-ml-v1 image.
