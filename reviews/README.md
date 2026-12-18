# Reviews

## `review-2026-11-08/`: project review, evidence cutoff 8 November 2026

A long technical review of the whole project up to that date, prepared with AI assistance from the owner's design
statements and the saved project evidence. It is not peer reviewed.

- [`Review.md`](review-2026-11-08/Review.md): the review itself. Start with the abstract and sections 1-3.
  Appendix A was written as a hand-off brief for another AI collaborator.
- `data/`: key measurements and image hashes as CSV.
- `figures/`: a summary chart.
- `evidence/`: the per-experiment reports, results tables and charts the review cites (Markdown, CSV, SVG).

Read it knowing its date. On 8 November the PCIe link did not work yet; it worked from 16 November. Its main
conclusion still holds: incremental computation, event-driven dataflow, change-based inference, programmable I/O
and FPGA streaming are existing fields, and the possible contribution is a useful, reproducible contract with a
demonstrated benefit, "not merely using comparators and registers".

### What was left out of this copy
- The PDF and HTML renderings, the review zip package and the rendering/collection scripts. The Markdown is the
  same text.
- The raw evidence: about 550 JSON records, 44 logs, full file inventories with checksums, and source snapshots.
  Source code is in the sibling repositories.
- Duplicates of files that are elsewhere in this repo (the test reports, the engineering log, status notes).
- Links inside the review and the evidence notes point to the original project tree. Many of those targets are not
  in this repository; the code is in the sibling repositories.
- Private paths were replaced with `<NAS>` or `%TEMP%`.
