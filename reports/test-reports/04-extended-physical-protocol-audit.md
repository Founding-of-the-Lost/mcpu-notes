# Extended physical protocol audit

Report 04 | **Physical robustness and state-preservation checks** | Experiments recorded: 2026-10-26

## Question

Are malformed requests rejected without modifying retained state?

## Method

Unchanged stream-v2 bitstream. Model and closed-form directed oracles check responses and retained state. Four deterministic seeds exercise masks, bypass, resets, repeated addresses and sequence wrap.

## Results

| Group | Coverage; all PASS |
| --- | --- |
| Address/lane/bit | 8192 cases, set and return to zero |
| Mask semantics | 8192 bit/lane cases, both directions |
| Output packing | All 256 lane bitmaps |
| Batch boundaries | Every legal count 1..32 |
| Request corruption | 336 single-bit corruptions |
| Illegal fields | Every invalid byte-valued version/command/flag/address/count |
| Truncation | 1067 prefixes, lengths 2..1068 of maximum 1069-byte request |
| Random soak | 65536 updates / 524288 values |

Extended campaign: **6,006 requests / 803,200 valid input values / 428.383232 s**, zero unexpected responses or value mismatches. Combined streaming total **7,138 requests / 1,086,816 values** = initial 406 + extended 6006 + grid 320 + hardening replay 406.

## Interpretation and limits

Coverage rows overlap; do not sum them as request totals. Prefixes 0/1 are finder states, not claimed timeout cases. About seven minutes of finite testing is not multi-day endurance or analog/electrical qualification. No bandwidth, energy or application speed advantage established.

## Evidence

- [REPORT.md](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/REPORT.md)
- [physical-audit.json](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/results/physical-audit.json)
- [audit-summary.json](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/results/audit-summary.json)
- [hardware-audit.log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/logs/hardware-audit.log)
- [post-hardening-hardware.json](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/stream-v2/audit/results/post-hardening-hardware.json)

Prepared from existing saved records; this reporting task did not rerun the experiment. Historical README statements about the currently loaded image are superseded by the latest recorded incremental-ml-v1 image.
