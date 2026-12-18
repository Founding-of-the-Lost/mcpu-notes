# Reports

## `test-reports/`: test reports and research drafts (October 2026)

The project's own write-ups of the on-chip experiments, made on 2026-10-26 from the saved evidence.
They are engineering reports, not peer-reviewed papers.

- [`test-reports/README.md`](test-reports/README.md): index of the 23 test reports.
- [`test-reports/Research-Papers.md`](test-reports/Research-Papers.md): two research-paper drafts.
  1. *Stateful Parallel Prefiltering Before a Cached Serial Consumer*: about 18x fewer pipeline cycles in a sparse
     case; 1.0x for dense input.
  2. *Exact Stateful Delta Inference for a Quantized Neural Classifier on Kintex-7*: 5.356x fewer cycles for
     single-pixel changes; slower for unrelated frames.
- `All-Reports.pdf` / `All-Reports.html`: all 23 reports in one document.
- CSV tables, SVG figures, and `research-source/` (the script and input data used to build the papers).

The classifier work used the UCI "Optical Recognition of Handwritten Digits" dataset (Alpaydin and Kaynak, 1998,
CC BY 4.0). The dataset itself is not included.

Links to `../incremental-ml-v1/...` and `../backups/...` point to the original project tree and are broken here.
In the PDFs those links were removed.

## `engineering-log-oct-nov-2026.md`

The running engineering log from 26 October to 8 November 2026 (about 120 KB). It is dense and written as notes,
often with spaces missing. It records every step of the on-chip experiments and the long PCIe bring-up, including
the failed hypotheses. Later PCIe work (v26-v39) is in the `mcpu-pcie-bringup-log` repository.
