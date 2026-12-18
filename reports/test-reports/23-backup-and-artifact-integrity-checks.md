# Backup and artifact integrity checks

Report 23 | **File-hash verification** | Experiments recorded: 2026-10-26

## Question

Are earlier experiments preserved and saved build inputs tied to the tested artifact?

## Method

Timestamped pre-classifier project copy, file lengths and SHA256 compared against sources. Reverify backup at completion; compare saved RTL/model/pin hashes against synthesis manifest. Preserve raw logs, executable, bitstream and decoded results.

## Results

**154 files /40358263 bytes** backed up; all hashes match. All 154 backup hashes reverified after classifier work. **15 classifier build-input hashes** match tested synthesis sources. VERIFIED.json records 30 physical passes,5 Rust tests, formatting/Clippy. Classifier inventory covers 58 files at that checkpoint (excludes its own hash).

## Interpretation and limits

Project snapshot, not full OS/WSL image, independent off-site copy or configuration readback attestation. Hashes identify files; they do not prove algorithm correctness. Preparing Papers does not modify or rerun experiments. 

## Evidence

- [VERIFIED.json](../incremental-ml-v1/artifacts/VERIFIED.json)
- [SHA256-inventory.json](../incremental-ml-v1/SHA256-inventory.json)
- [SHA256SUMS](../incremental-ml-v1/artifacts/SHA256SUMS)
- [SHA256-inventory.json](../backups/mcpu-before-ml-2026-10-26-191846Z/SHA256-inventory.json)
- [BACKUP-VERIFIED.json](../backups/mcpu-before-ml-2026-10-26-191846Z/BACKUP-VERIFIED.json)

Prepared from existing saved records; this reporting task did not rerun the experiment. Historical README statements about the currently loaded image are superseded by the latest recorded incremental-ml-v1 image.
