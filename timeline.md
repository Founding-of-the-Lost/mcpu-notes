# Timeline

All dates are 2026. "vNN" is the build number used in the PCIe work. Details for each step are in the
[engineering log](reports/engineering-log-oct-nov-2026.md), the [November review](reviews/review-2026-11-08/Review.md)
and the `mcpu-pcie-bringup-log` repository.

## October: the idea on-chip (board over UART, no PCIe)

| Date | What happened |
|---|---|
| Oct 26 | Comparison bank: parallel retained-state comparators, formally verified and mutation-tested. Streams over UART. |
| Oct 26 | Sparse prefilter pipeline: about **18x** fewer pipeline cycles for a cached serial consumer. Dense input: 1.0x. |
| Oct 26 | Exact delta inference: a small quantized digit classifier that updates only from changed pixels. **5.356x** fewer cycles for single-pixel changes; slower (0.73-0.89x) for unrelated frames. |
| Oct 26 | 23 test reports and two research-paper drafts written up ([reports](reports/)). |
| Oct 26 | grid-control v1, banked-control v2, dirty-control v3, stream-control v4: memory-control variants with CPU and power comparisons. |
| Oct 27 | node-fabric v5: 16 parallel nodes, reconfigured at runtime without rebuilding the FPGA. v6 speed and v7 prefetch improvements. |
| Oct 28 | node-context v8 / C11: four independent state contexts over 128 KiB of on-chip memory. Notification-stream and GPU-reference side experiments. |

## Late October to mid November: PCIe with open tools

| Date | What happened |
|---|---|
| Oct 29 | PCIe bring-up starts: a control mailbox around the C11 engine, open toolchain (Yosys + nextpnr-xilinx + prjxray). |
| Oct 30 - Nov 8 | The link does not train. Many diagnostic builds (v1-v25): clock scans, OOB, receiver diagnostics, GTX self-tests. A real clock-buffer bug and a packer bug (dropped `CPLLREFCLKSEL` ties) are found. |
| Nov 8 | Project review written ([reviews](reviews/)). It already says the core fields are not new. |
| Nov 9 | The vendor's own demo enumerates, but only from flash and after a full power cycle. Warm restarts after a JTAG load never work. |
| Nov 12 | The open-source link finally trains: fast SPI boot, hand-routed selector ties, PCIe input delays. |
| Nov 13-15 | v27-v29 train but Windows sees nothing. Received packets vanish: a PCIe buffer RAM had its output-register clock unconnected. |
| Nov 16 | **v30 enumerates** as a Gen1 x1 PCIe device. |
| Nov 19-23 | v33: C11 engine at 40 MHz over PCIe; all recorded campaigns replay byte-identical. |
| Nov 24 | **Control B:** good CPU software beats the card end to end on every original benchmark. The CPU can't be beaten on data it already holds. |

## Late November to December: change filter, DMA, 1 GB

| Date | What happened |
|---|---|
| Nov 26 | v34: change-scan block over a 256 KB card buffer. v35: wider MMIO reads. Fair rematch: about +20% CPU offload at 16 changes. |
| Nov 30 - Dec 2 | v36: bus-mastering DMA into one fenced host buffer. Odd-length write bursts of 3+ DWORDs wedge the card's TX. |
| Dec 6-8 | v37: bursts padded to even length; DMA verified. Honest result: about break-even with a CPU diff at 256 KB. First "walk". |
| Dec 8 | Plan for a 1 GB experiment with win criteria fixed before building. Desk model (M0). **DDR3 1 GiB working on the open flow** (M1). Filter simulated at full size (M2). Board field notes written. |
| Dec 9 | **1 GB experiment passes:** 59x less wall time than copy-plus-diff at 1% changed, 1000/1000 frames exact. Same day: with the data already in host DDR5, the CPU wins at 1% and above. |
| Dec 9 | MCPU Lab GUI. A friend points out that MMU dirty bits already do this job for CPU writes. North star and prior-art search written. Retrospective written. |
| Dec 10 | Project archived and paused. Restarted the same day as a platform effort: PCIe Gen1 **x4** build (v39) passes timing offline. Not yet tested in hardware. |
| Dec 16 | Decision to share everything as organised repositories. |
