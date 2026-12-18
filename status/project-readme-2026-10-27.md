# FPGA experiments

Current implementation: [node-prefetch-v7](node-prefetch-v7/README.md). Physically verified 1.488x dense-memory and 1.665x sparse-memory speedups over v6, with programmable capacity and exact output preserved. [Full results](node-prefetch-v7/RESULTS.md). These are internal FPGA gains; whole-application CPU enhancement and power remain unmeasured. The verified [v6 optimization](node-speed-v6/RESULTS.md) and full backup remain preserved.

Previous framework:  [node-fabric-v5](node-fabric-v5/README.md), a programmed/tested CPU-configurable retained-memory and node framework. Sixteen parallel nodes,32memory banks, runtime connections/operations, atomic configuration and lossless tagged output queues run without rebuilding the FPGA image. See [physical results](node-fabric-v5/RESULTS.md). All six configurations passed on the same image;6,301full request/reply records and100independent client frames are preserved. External DDR/GPIO/peripheral adapters and CPU/power advantages are not demonstrated. Previous [v4 results](stream-control-v4/RESULTS.md), power investigations, papers and verified backups remain preserved.

Previous MCPU experiments are preserved under backups/. LATEST-MCPU-BACKUP.txt points to the SHA256-verified snapshot. The known-good onchip-v3 bitstream and restore instructions are in the backup.

Project sources and reports live here. Windows temporary folders and separate /opt/mcpu-ml-* Linux folders are disposable build/training caches, not the authoritative source location. Earlier FPGA tool installations remain untouched.

Test reports: [Papers index](Papers/index.html), [complete printable PDF](Papers/All-Reports.pdf), and [Markdown index](Papers/README.md). The collection covers all recorded test campaigns through the incremental classifier experiment.

