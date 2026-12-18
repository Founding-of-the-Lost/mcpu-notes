# Review

## MCPU: architecture, experimental evidence, implementation history, and continuation handoff

**Evidence cutoff: 8 November 2026, America/Chicago. Version 1.0.**

Technical review and research handoff prepared with AI assistance from the user's design statements and preserved project artifacts. Not peer reviewed. Author names and affiliations are not assigned. This document does not claim novelty, product readiness, complete correctness, or a working PCIe connection. Preparation of this review did not reprogram hardware, retrain models, rerun benchmarks, restart Windows, or modify boot flash.

The project owner originated the MCPU concept. Architectural proposals introduced during development are identified as implementations or suggestions, rather than retroactively attributed to the original idea. The intended long-term outcome is working open-source hardware; distribution licensing of the original code remains undecided.

### How to use this package

Read sections 1–3 first for purpose and current state; sections 4–10 for the architecture and evidence; sections 11–16 for PCIe and toolchain diagnosis; sections 17–22 for a continuation plan, limits, and artifact map. Appendix A is a compact instruction block for a new AI collaborator. The complete preserved reports and numerical summaries in `evidence/` and `data/` complement this manuscript. `Evidence-Manifest.csv` records the source path and SHA256 of each copied evidence file. `Project-Map.csv` inventories project locations within its explicitly recorded traversal scope. Raw waveforms, bitstreams, long logs, source repositories and private flash archives remain at their original project locations; this is a review package, not a complete machine image or a relocation of the project.

The authoritative project root is:

```text
<NAS>\FPGA
```


## Abstract

The Memory Control Processing Unit (MCPU) is a proposed CPU-controlled, retained-state, programmable data-preparation framework. It compares relevant new observations with previous state, suppresses unnecessary downstream work, composes low-level reactions, and supplies prepared updates to the main processor. The principal objective is CPU enhancement through work elimination and organization, rather than replacing the CPU or merely relocating the same work.

Several mechanisms have been implemented and physically tested on a Kintex-7 Base C-FMC board. An early on-chip sparse pipeline reduced internal cycles by about 18× relative to a cached serial-consumer control. A fixed quantized classifier achieved exact integer delta inference and 5.356× fewer cycles on synthetic single-pixel updates; unrelated inputs were slower incrementally. Later implementations support runtime-programmed node operations, sources, masks, feedback, atomic configuration, tagged notifications, and four independent state contexts over 128 KiB of on-chip retained memory. The final validated C11 context implementation produced 30,311 audited request/reply records plus 237 separately classified reply-only frames. It achieved near-one-row-per-clock steady-state issue across independent contexts, not single-stream instantaneous computation.

These experiments establish bounded functional capability and several internal FPGA improvements. They do not establish whole-application CPU enhancement, energy savings, external-memory bandwidth acceleration, practical SLAM acceleration, large-model training, or DDR5 support. Efficient CPU components often outperformed these FPGA kernels. PCIe integration has become the current deployment blocker: four lanes detect remote receiver termination and startup clocks run for roughly 4.6 seconds, but no valid received training data or Windows endpoint has been demonstrated. Tool defects were found and corrected without resolving the link. V25, an internal lane-0 PCS diagnostic using the local host reference clock, is loaded and awaiting a meaningful startup-clock test. This review preserves successful results, negative results, failed hypotheses, software and tool limitations, and the exact continuation state.

## 1. Original objective and user intent

The idea began with a practical question: why should a small MCU repeatedly coordinate individual display pixels or GPIO actions when parallel hardware could act on many outputs at once? The concept expanded from displays and GPIO to concurrent sensors, retained observations, state-change detection, and memory-directed preparation. The user's analogy is a bank or network of neurons made from comparators and registers, whose connections and interpretation the main CPU can configure.

The established objective is a reusable baseline framework, with memory/state handling as a principal proof of concept. A stream can be filtered before another node sees it. The CPU should configure expected data and relevance, then receive compact attention signals or prepared values. The CPU retains responsibility for high-level policy and behavior changes. Parallel memory sources and configurable low-level operations are intended to reduce repetitive inspection, bookkeeping, and rearrangement.

The user does not require the FPGA to outperform the desktop CPU as a standalone processor. The important unresolved question is whether **CPU plus MCPU completes useful work with less CPU involvement, acceptable latency, and favorable total resource use**. Sparse workloads are an especially plausible opportunity, but the intended framework also includes data shaping when all inputs change.

Applications discussed include sensors, robotics, GPIO control, memory aggregation, GPU input preparation, and incremental inference or SLAM. Those examples define motivations; they are not all implemented applications. A 1,000× reduction in selected unnecessary work is a hypothesis, not a measured general speedup. Autonomous learning or retraining of the hardware's behavior was discussed as a possible future direction; the user subsequently prioritized a stable finished core and concrete evidence first.

### 1.1 Requirements versus chosen implementations

| Category | Established intent | Current evidence or implementation choice |
| --- | --- | --- |
| State retention | Remember relevant prior inputs/results | Comparators, BRAM, node histories, integer classifier sums implemented |
| CPU control | Change behavior without manually redesigning each application | Runtime node descriptors, masks, sources and atomic COMMIT implemented |
| Work suppression | Avoid irrelevant downstream work | Measured publication/capture/MAC reductions; some elapsed-cycle gains |
| Parallel preparation | Feed useful values to processing lanes | 16-node bounded graph and 32-bank on-chip data paths |
| General framework | Reusable open-source foundation | Bounded operations and contracts; not arbitrary computation or a universal driver replacement |
| Direct ingress | Avoid having CPU copy/inspect every observation first | Mostly resident or internally generated test data; live external integration remains absent |
| Adaptation | Potential future automatic policy improvement | Not implemented; no hardware training mechanism established |
| Very low latency | Minimize overhead and attention-message size | Pipeline throughput and compact event prototype studied; CPU-cycle delivery not demonstrated |

A systolic array, neural mesh, hierarchical routing, compiler, learned policy or partial reconfiguration is not a settled requirement merely because it was discussed. The existing runtime graph is a concrete implementation path, not a proof that other architectures are invalid.

## 2. Current state: read before touching hardware

### 2.1 Three different images must not be confused

| Role | Identity | What it actually is |
| --- | --- | --- |
| Latest broad validated application core | C11, under `node-context-v8/candidate11` | UART-controlled 16-node, four-context MCPU framework; 50 MHz; 128 KiB on-chip state |
| Persistent SPI boot image | Full Gen1 x1 MCPU control endpoint, bitstream hash `a70318f018a1e7e068dd362eac5a46bb159d38cb3a64e8ae1128535669541176` | Previously approved boot image; does not have demonstrated PCIe enumeration |
| Last confirmed running volatile SRAM image | V25, hash `4999a21446dfd2661f85795e775de318f462ff4f3e23b5992da06a485156eb73` | Internal lane-0 PCS PRBS diagnostic; **no PCIe hard core, no application, no endpoint to enumerate** |

V25 is not the MCPU application and cannot be used to measure its CPU benefit. V24 is a minimal Gen1 x4 connection diagnostic, also not the full application. Power loss discards the volatile diagnostic and can boot the older persistent image. A Windows warm restart is intended to preserve FPGA SRAM while the host starts link training, but retained identity must be checked rather than assumed after any power event.

The latest saved V25 receipts show successful load, 12 valid JTAG records, advancing system heartbeat, and no completed PRBS run while the local host reference was absent. No V25 automatic startup-result file was present when this review checked the saved records. Do not convert this pending test into either a pass or a lane-damage conclusion.

### 2.2 Immediate checkpoint and latest Windows action

V25 stage: `%TEMP%\mcpu-gtx-selftest-v25-local-host-ref`. The canonical copy and startup-ready backup are in the FPGA project. `STARTUP-READY.json` binds the running candidate hash and records `ready_for_user_restart=true`. HKCU RunOnce entry `MCPU_V25_ReadOnlyStartup` was registered to run `auto-read-on-login.ps1`, which invokes a read-only JTAG collector. Registration is historical evidence, not a guarantee that it remains present after another login.

The last attempt to avoid a reboot ran `pnputil /scan-devices`. Windows returned **Access is denied**, exit code 5. No successful rescan, device restart, root-port reset, FPGA reprogramming or host restart occurred in that action. A subsequent read still showed no completed V25 PRBS run. The access denial came from Windows execution privileges, not from automatic safety review or evidence of defective FPGA hardware.

A rescan, a PnP device restart, PCIe link retraining, secondary-bus reset, slot power cycling, and FPGA reconfiguration are different operations. A GPU with an established driver/device identity can support recovery paths unavailable to an unenumerated endpoint. Whether a safely targeted host action restores the needed reference clock here is **unmeasured**. Do not reset a guessed bridge or all PCI devices; the actual slot-to-root-port mapping is not conclusively established.

### 2.3 What has and has not succeeded

| Statement | Status |
| --- | --- |
| Retained-state comparison and payload filtering work under tested contracts | Demonstrated in simulation/formal checks and finite physical campaigns |
| Exact fixed-model incremental integer inference is feasible | Demonstrated for one small trained classifier |
| CPU-configurable node framework runs without rebuilding HDL per graph | Demonstrated within its bounded instruction/source set |
| Scheduling, memory prefetch and independent-context pipelining reduce FPGA clocks | Demonstrated on matched internal workloads |
| Current PCIe link works | Not demonstrated; endpoint remains unenumerated in endpoint-image tests |
| Current V25 should appear in Device Manager as Xilinx PCIe | False; V25 intentionally has no endpoint |
| DDR3 controller or DMA works | Not implemented/validated |
| DDR5 DIMMs, GPU VRAM peer access, or host-RAM coherence are supported | Not implemented/validated |
| Total CPU-plus-MCPU application time or energy is improved | Not measured |
| FPGA board power is known | No reliable watts/joules measurement |

## 3. Evidence standards and interpretation

This project combines several kinds of evidence. They must remain separate:

1. **Specification or proposal:** explains an intended behavior or a future experiment; not implementation evidence.
2. **Host model or synthetic decoder test:** establishes the behavior of that software on its tested inputs, not live-device success.
3. **RTL simulation:** finite digital traces in Icarus or XSim; idealized clocks and declared primitive models do not establish analog link behavior.
4. **Formal proof:** only the exact properties, dimensions, initialization and assumptions proved. Early bank induction does not prove the later whole graph or bitstream.
5. **Synthesis/place/route and serialization audits:** useful structural, setup and database-relative checks, not full vendor timing, CDC, analog or RTL-to-silicon equivalence signoff.
6. **Physical on-chip experiment:** real programmed-board counters and checked outputs, with its declared workload and timing boundary.
7. **End-to-end application measurement:** includes acquisition, transfers, CPU interaction, correctness and energy as relevant. This remains the major missing performance milestone.

A physical counter saying 'pass' is not accepted without its oracle, packet identity, validation scope and positive fault controls. A return code of zero does not prove routing timing or XSim assertions passed. Fingerprints and CRCs can collide and do not replace direct state checking; CRC is not authentication. Hashes identify files, not correctness. Offline `bitread` parses an assembled file; it is not a physical readback of the running FPGA.

All ordinary 50 MHz time conversions use the board's nominal, uncalibrated oscillator. A reported achievable route frequency is timing margin, not the actual operating rate or a measured maximum. Many builds use a conservative -1 database for a vendor-identified -2 part. This does not make the open flow equivalent to complete commercial signoff.

Counts from overlapping campaigns must not be summed as independent tests. Three loads with twelve retained snapshots each are three initializations, not 36 independent trials. The classifier's repeated frames do not expand the 1,797 unique held-out accuracy examples. Ratios are stated with numerator and denominator; a work-count reduction is not automatically a speed or energy reduction.

## 4. How the MCPU mechanism works

For a simple retained cell, new input X is compared against the previous accepted value P under relevance mask M. A publication condition can be first-observation OR `((X XOR P) AND M) != 0`. The history updates on every accepted observation, including suppressed ones. This detail prevents accidental comparison against an arbitrarily old last-published value. Reset and interpretation changes need explicit semantics.

The early comparison bank updates eight lanes concurrently. Later nodes select operands from memory, previous outputs, constants and a logical epoch. They retain relevant operand history, conditionally capture candidate results, commit state, and decide whether to publish. A queue separates production from CPU consumption. Configuration changes are themselves dependencies and invalidate caches under the implementation's COMMIT contract.

The critical distinction is **unchanged raw value versus still-valid dependent result**. A timer, another input, graph edit, threshold, robot pose, weight matrix or coordinate frame can invalidate a computation even when one sensor reading is unchanged. Correct work suppression needs an explicit dependency and invalidation model. The existing framework expresses a bounded subset with source masks, graph edges, logical epoch/always conditions and commit invalidation. It is not automatic arbitrary-program dependency discovery.

### 4.1 Mathematical example: exact delta inference

For the fixed integer classifier:

```text
A_j(t) = B1_j + sum_i W1_ij * X_i(t)
H_j(t) = min(255, floor(max(A_j(t), 0) / 32))
Y_k(t) = B2_k + sum_j W2_jk * H_j(t)
```

Maintain the unrounded A and previously completed H and Y. Apply changed-pixel contributions `W1 * delta_X` to A, recompute the nonlinear/quantized H from complete updated A, then apply `W2 * delta_H` to Y. With a valid prior invariant and bounded arithmetic, this matches full recomputation of the **integer model**. Applying a nonlinear function directly to deltas would not generally be equivalent. Model changes require invalidation; runtime weight loading was not implemented in that experiment.

### 4.2 Necessary conceptual corrections

- An unchanged SLAM point may require new work after pose, map interpretation or optimization state changes. No SLAM correctness/performance result exists here.
- A programmable peripheral engine still needs a host transport, ownership, discovery, synchronization and usually driver support. It does not universally eliminate drivers.
- Runtime descriptor changes select implemented hardware behavior. They do not physically re-place the FPGA. A new synthesis/place/route build can create a different physical layout; loading a bitstream changes configuration. Partial reconfiguration and online weight training are separate, unimplemented mechanisms.
- More GPIO or more RAM chips alone does not guarantee proportional throughput. Memory channels, ports, controller schedules, routing, feedback, queue space and ingress/egress matter. Mirroring data or striping storage has capacity/transfer costs; no multi-drive or 100-SRAM experiment was performed.
- Latency and initiation interval differ. A pipeline can accept a new independent item each clock while each item takes several clocks to complete. A single dependent stream cannot use all independent-context parallelism.
- An extra clock is an additive delay, not inherently an exponential doubling at every stage. Going from one to two cycles doubles that particular latency; going from two to three is 1.5×, not another doubling. Dependencies and overlapped stages determine throughput.
- One 32-bit attention word is not delivery in one CPU clock. At 50 MHz one FPGA clock is nominally 20 ns; PCIe transactions, queues, synchronization and CPU notification add latency. 'Near instant' requires a workload-specific budget and a measurement boundary.

## 5. Early experiments: comparison bank, transport and the 18× result

Sources: [original prefilter manuscript](evidence/Papers/Research-Paper-01-Stateful-Prefiltering.md) and [supporting test index](evidence/Papers/README.md).

### 5.1 Functional and protocol foundation

The first bank retains 8 lanes × 32 addresses × 32 bits = 256 values = 1 KiB. Its finite scoreboard covered 6,000 cycles, 2,558 accepted inputs and 2,548 event batches. A physical synthetic counter trial accepted 524,288 scalar observations and produced 524,288 bypass publications, 512 filtered publications, or 256 initial publications with a zero mask. The 1,024× and 2,048× figures are **publication reductions**, not measured CPU speed or energy gains.

Full-payload streaming then checked actual address/lane/value events rather than counts alone. The combined stream campaign recorded 7,138 requests and 1,086,816 valid input values. It already includes the initial 406 requests, extended 6,006, density-grid 320 and hardening replay 406. Coverage included all 256 lane masks, legal batch lengths, address/lane/bit transitions, 336 single-bit request corruptions, 1,067 truncated prefixes and seeded random traffic. These coverage categories overlap.

UART tests verified 3,073 valid receive frames, 256 transmit-byte waveforms, and approximately ±2.1% modeled baud mismatch. Initial phase-testing mistakes were corrected and retained as failed approaches. Eleven early Rust tests included 1,130 incomplete prefixes, 9,040 single-bit corruptions and 10,000 arbitrary plus 10,000 structured decoder cases. A success/accepted-zero decoder gap was corrected and replayed against hardware.

Formal verification of the actual early bank passed base steps 0–2, induction at step 2 and five reachability covers. Properties cover first publication, masked history updates, reset validity and stalled output stability. Five intentionally defective RTL copies each generated real counterexamples. Initial deep exploration and direct SAT timeout were failed strategies, not proof passes or DUT failures. The later timing-optimized bank received fresh proof checks.

### 5.2 Transport cost was an early negative finding

UART is 115200 baud, 8N1: a theoretical 11,520 payload bytes/s before protocol overhead. An early 65,536-input sparse trace returned only 263 values, yet took 24.519 seconds over UART. Cached PC processing took microseconds in component measurements. Prepared CPU consumers sometimes performed much less work, but preparation/transport were excluded; those ratios were not total FPGA speedups. Dense wire output could expand beyond request size.

This is why later autonomous experiments generated or stored the workload on the FPGA and used UART only to configure and report. That isolates compute feasibility and removes UART from timed input delivery. It does not solve real-world data ingress.

### 5.3 Matched autonomous prefilter pipeline

The on-chip source, 8-lane front bank, cached serial worker, arithmetic kernel, clock and result map are shared between bypass and filtering modes. The worker already caches values and recomputes only useful changes. Thus the front filter's gain is avoided repeated inspections/backpressure, not credit for arithmetic the baseline needlessly repeats.

Each useful update runs a 1–16-round toy kernel. For eight rounds, selected measured pairs are:

| Input change pattern | Baseline cycles | Filtered cycles | Baseline / filtered | Useful jobs in either mode |
| --- | --- | --- | --- | --- |
| Dense | 85,983,234 | 85,983,234 | 1.000000× | 8,388,608 |
| About half | 52,429,826 | 44,041,474 | 1.190465× | 4,194,432 |
| About 1/16 | 23,070,594 | 6,293,890 | 3.665554× | 524,528 |
| About 1/1024 | 18,941,946 | 1,051,088 | 18.021275× | 8,447 |
| Unchanged after initialization | 18,876,418 | 1,051,088 | 17.958932× | 256 |

A longer sparse pair over 134,217,728 values took 303,040,506 versus 16,779,728 cycles: 18.059918×. The full campaign had 40 normal runs forming 20 pairs plus two deliberate physical result-corruption runs. All normal final results/counters matched; each fault was detected. Across those 42 runs, 791,810,560 scalar observations were accepted and 10,752 result-cell checks performed. Full paired data are preserved, including dense controls with no advantage.

Timing includes source stalls, processing and drain, but excludes setup, final checking and UART. A separate checker reconstructs expected final values and results rather than reusing the worker cache. A Rust predictor and a literal scheduler cross-check cycle expectations. The bank's initial 43.69 MHz build was rejected; a payload-enable optimization passed fresh formal checks and final 52.82 MHz routing against a 50 MHz target.

**Conclusion within scope:** a parallel stateful front end can spare a cached serial consumer substantial inspection work. This is the source of the approximately 18× result, not a desktop CPU, PCIe, external-memory or energy benchmark. The front bank still receives and compares every input.

## 6. Exact incremental classifier: the 5.356× result

Sources: [classifier manuscript](evidence/Papers/Research-Paper-02-Exact-Delta-Inference.md) and [physical summary](evidence/incremental-ml-v1/artifacts/physical-summary.json).

### 6.1 Training and numeric contract

The model is a 64-input, 32-hidden-ReLU, 10-output classifier using UCI Optical Recognition of Handwritten Digits. Its official split is 3,823 training samples from 30 writers and 1,797 held-out samples from 13 different writers. CPU-side scikit-learn training used seed 1729, early stopping and 141 iterations. **Training did not run on the FPGA.** The recorded environment was Python 3.14.4, NumPy 2.5.4 and scikit-learn 1.9.1.

Weights are signed 8-bit with power-of-two scaling; hidden activations are unsigned 8-bit with shift 5; sums, biases and output scores are signed 32-bit. Bounds 30,053 and 320,224 cover permitted intermediate integer states. The integer model correctly classified 1,722/1,797 unique held-out examples (95.83%); the float model classified 1,724/1,797 (95.94%). 'Exact' refers to matching the integer contract, not identical floating results.

### 6.2 All measured scenarios

Both modes share one serialized MAC path. Ordinary inference already skips zero operands and caches identical frames. Five sequences total 2,705 frames; two modes and three repetitions yield 30 physical runs and 16,230 frame inferences.

| Sequence | Frames per run | Ordinary cycles | Incremental cycles | Ordinary / incremental |
| --- | --- | --- | --- | --- |
| Unrelated held-out digits | 1,797 | 5,178,301 | 5,810,357 | 0.891219× |
| Identical-image repetition | 128 | 20,654 | 20,622 | 1.001552× |
| Synthetic single-pixel changes | 256 | 1,028,276 | 191,984 | 5.356051× |
| Progressive drawing | 520 | 495,444 | 245,224 | 2.020373× |
| Extreme zero/full transitions | 4 | 11,116 | 15,264 | 0.728249× |

The sparse case corresponds to nominal internal compute times of 20.566 ms versus 3.840 ms. Input-to-hidden MACs fall from 414,560 to 9,120 (45.456×), but hidden-to-output MACs fall only from 61,050 to 52,440 (1.164×). Total MAC reduction is 7.726×, not the same as the measured 5.356× cycle ratio. A single pixel can influence many hidden neurons.

Unrelated digits are about 12.2% slower incrementally, and extreme transitions about 37.3% slower. Identical repetition is essentially a tie because both modes cache it. Drawing/perturbation frames have unscored labels; they are not independent digit-recognition accuracy samples or natural video.

### 6.3 Verification and limitations

Independent NumPy and Rust implementations compare all raw sums, hidden values, scores and classes. Complete RTL replay, UART simulation, three detected simulated teacher/weight/class mutations and per-frame physical teacher checking support agreement. Thirty physical runs reported zero state mismatches. Checking and UART are outside the compute counter; input images arrive from embedded ROM during the run.

The test instrument mapped to 4,411 cells, two DSP48E1, 193 RAMB18E1 and 50 RAMB36E1. Much memory holds inputs and teacher state, not a production accelerator's minimal working set. Route estimate 94.89 MHz passed 50 MHz; hardware still ran at 50 MHz. Runtime model loading, large-model training, natural video, GPU/CPU comparisons and power measurement were not implemented in this experiment.

This is the second research manuscript's result. It should not be merged with the 18× synthetic prefilter case or presented as one universal accelerator speedup.

## 7. Memory/control implementation lineage

Sources: [grid results](evidence/grid-control-v1/RESULTS.md), [banked results](evidence/banked-control-v2/RESULTS.md), [dirty-state results](evidence/dirty-control-v3/RESULTS.md), [stream results](evidence/stream-control-v4/RESULTS.md), [v6 results](evidence/node-speed-v6/RESULTS.md), [v7 results](evidence/node-prefetch-v7/RESULTS.md).

These revisions are separate bounded experiments, not a single continuously measured architecture. CPU comparison ratios below use their stated component boundaries; selecting the fastest CPU method per case is an optimistic CPU envelope, not a measured adaptive software dispatcher.

| Revision | Main change | Physical evidence | Performance interpretation |
| --- | --- | --- | --- |
| Grid-control v1 | 128 KiB grid, 16 overlapping regions, runtime tile maps/rules, ordered updates | 1,478 records; 108 runs; 547 frames; 19,565,622 observations | CPU won 24/24 cases; FPGA/CPU time 4.305–859.385× |
| Banked-control v2 | 32 bank-parallel lanes; factored additive bank/region summaries | 612 requests; 56 runs; 782 frames; 43,329,216 observations | FPGA nominally ahead in 1/24 cases, only 1.02462×; near parity, not robust acceleration |
| Dirty-control v3 | Rebuild only changed bank dependencies; active-lane and actual RAM enables | 692 requests; 112 runs; 1,006 frames; 43,422,400 values | Internal compute gains 1.000–1.492×; read-enable reduction is not a power ratio |
| Stream-control v4 | Overlap ordered reads, compare/update and writeback; faster full checker | 802 commands; 148 runs; 1,114 frames; 44,633,092 values | Up to 2.981× compute gain over v3; efficient CPU still won 24/24 cases |
| Node-fabric v5 | General bounded node operations, runtime routing, shadow commit, tagged FIFO | 6,301 request/reply records; 140,153 ticks including client test | More general programmability; suppression alone did not reduce six-clock tick schedule |
| Node-speed v6 | Source reuse, no-work stage skip, guarded quiet batching | 14,114 records; 19 matched cases, 57 measured pairs | Changing feedback/counters 1.5× faster than v5; best CPU won 19/19 component cases |
| Node-prefetch v7 | Overlap next row read with processing; preserve committed versus prefetched data | 18,953 records; direct v6 baseline and independent client | Dense64 384→258 clocks; sparse2048 10,253→6,159; no new CPU/power claim |
| Context v8, final C11 | Four independent retained contexts through shared five-stage graph | 30,311 full pairs plus 237 reply-only frames, final audits | 3.25–3.99977× versus same-image issue control; dense64 v7 258→68 sink clocks |

### 7.1 What the early aggregate engines did

The grid/bank revisions maintained sums, squared sums, nonzero/member counts, thresholds and publications over retained state. The v2 vocabulary is unions of complete banks; it is not a drop-in replacement for v1's finer tile maps. Direct RAM pattern tests wrote and read all 65,536 retained words, tested boundaries and walking bits, and detected deliberately corrupted summaries. These are on-chip BRAM workloads with shared row schedules, not tests of 32 independent physical storage devices.

The v2 comparison examined 24 matched cases and 87 CPU candidate records. Nominal CPU/FPGA ratios ranged from 0.052× to 1.025×. The largest loss is about 19.2× relative to the selected CPU method; the lone nominal win is about 2.5%, within uncontrolled-frequency/scheduling and oscillator uncertainties. Earlier conversation about '23 cases' refers to the v2 losses, not the original grid's much larger losses or a later architecture's current results. Comparing these numbers with Linux-capable RISC-V chips without matched workload/power data is unsupported.

V3's dirty metadata reduced only invalidated summary work. Examples include 4 versus 128 bank visits across four one-active-bank frames, and zero versus 128 visits for a static zero trace. A 145× scheduled read-enable reduction did **not** mean 145× speed or power reduction. Full checking still scanned 65,536 words per frame outside the compute counter. Configuration membership edits rebuilt retained aggregates; threshold edits re-evaluated existing state even with no incoming data change.

V4 preserves these semantics while pipelining ordered snapshots. Compute improved by up to 2.98065× over v3, compute-plus-checker by 2.49186×, and complete engine schedule by 2.47431×; the maxima need not be the same case. Its optimized CPU envelope still won every case, with FPGA/CPU time 1.069–6.834× and dense snapshots around 1.52× slower. The fixed 640-byte UART reply alone takes about 55.6 ms. Such debug traffic hides microsecond-scale kernel gains in full request latency.

### 7.2 Why suppressed work and elapsed time diverged

V5 changed from a fixed statistics engine to configurable nodes. In an unchanged 4,096-tick control, relevance filtering scheduled 16 candidate captures versus 65,536 in diagnostic full evaluation: a 4,096× capture-count reduction. Both executions still took 24,576 clocks and published one logical frame. The filter saved scheduled captures, not tick time. Clock distribution and relevance checks remained active.

V6 then changed actual control flow: reuse of valid source rows, registered no-work decisions and safe batching of a provably immutable fixed-point network. Changing counters and coupled feedback improved from 393,210 to 262,140 clocks for 65,535 ticks. A completely quiet static job could advance in one kernel clock instead of 393,210 literal clocks. This is analytical elimination of known bookkeeping under the immutable-source contract, not 65,535 changing-data computations in one cycle. CPU baselines were allowed equivalent fixed-point, analytical and memoized shortcuts.

On the changing feedback job, optimized single-thread i7-14700 code measured about 838.099 μs versus FPGA 5,242.8 μs: CPU about 6.26× faster. Pure repeated memory jobs permitted memoization and produced extremely short software times. Those results must not be applied to unknown live streams or silently discarded because they make an FPGA comparison unfavorable.

V7 hides two memory phases behind current processing. Its first cold memory tick takes six clocks, subsequent changing ticks four. At 50 MHz that is nominal 120 ns first-row and 80 ns subsequent issue schedule, not one row each clock. A schedule-derived 800 MB/s for 32×16-bit rows every four clocks is **internal row inspection**, not measured host/DDR ingress. Feedback-only kernels were unchanged because memory prefetch cannot remove their dependencies.

## 8. Validated programmable node architecture

Sources: [node architecture](evidence/node-fabric-v5/ARCHITECTURE.md), [wire protocol](evidence/node-fabric-v5/PROTOCOL.md), [context protocol checkpoint](evidence/node-context-v8/PROTOCOL.md), [final C11 audit](evidence/node-context-v8/candidate11/artifacts/POST-CAMPAIGN-AUDIT.json), [physical context results](evidence/node-context-v8/candidate11/artifacts/context-results.json).

### 8.1 Capacity, sources and operations

The framework has 32 banks × 2,048 rows × 16-bit values = 65,536 words = 128 KiB. Sixteen nodes produce 32-bit retained values. Sources include any of the 32 bank windows, any of 16 previous-tick node outputs, an immediate constant and a logical epoch: 50 selectable sources. Fifteen defined operations implement comparisons, Boolean manipulation, arithmetic, conditional selection, accumulation and logical counters. Use the actual opcode definitions in the matching RTL/Rust source rather than inventing an instruction encoding from the operation names.

All nodes in one logical tick read the appropriate previous state, then commit together. A three-edge dependent chain needs three logical ticks for a new observation to reach its end. Feedback is explicit prior state, not an uncontrolled combinational loop. The memory banks have configurable starting windows but a shared row stride during a run. They are not asynchronous independent request queues or a full external-memory crossbar.

Graph descriptors are staged in shadow configuration. COMMIT activates a complete generation atomically and invalidates operand/source caches. It retains memory and node outputs, and previously queued frames keep their old generation tags. COMMIT is a new activation; trigger-sensitive accumulators may fire once even if the numerical operands are unchanged. It is not an idempotent configuration edit.

### 8.2 Publication, overload and ownership

A 16-frame FIFO carries selected prepared values, node masks, epochs and configuration generations. The engine stops safely at queue-credit limits; the host drains and resumes using exact remaining count, next row and, in context mode, next context. A partial run commits completed work. Reset intentionally discards queued state under a declared contract. Diagnostic sink mode counts publications while dropping payloads; it must not be reported as lossless transport.

The host must preserve interpretation metadata for each generation and run. Values in an unselected packet entry are not useful prepared output. A full queue requires flow control, not silent overwrite. A larger queue absorbs bursts but cannot compensate forever for a slower average consumer. No concurrent external writer may change resident memory during a run without a new synchronization/invalidation design.

### 8.3 V5–V7 wire contract versus C11

The UART family uses 115200 baud 8N1, little-endian integers, one outstanding command, a 24-byte request and a 160-byte reply. Requests begin A5 5A; CRC16-CCITT-FALSE uses polynomial 0x1021, initial 0xFFFF, no reflection. Native reply snapshots are distinct from the PCIe register ABI. Packet identity and reserved-field checks are mandatory.

V5 replies identify MCN5 / ABI8; V7 uses its documented MCN6 / ABI9 family. C11 replies identify MCN8 / ABI10. Do not send an old tool to a newer image merely because UART framing matches. Header, reserved-byte use, schedule counters and context fields changed across revisions.

Legacy command roles are query, reset, stage node, stage bank window, commit, write/read memory, execute, pop frame and read node. A node descriptor specifies operation, operand source selectors, flags, mask and immediate. The standalone command/validation dispatch adds three engine clocks; UART receive/serialize time is additional. The exact protocol snapshots are included in this package; matching source is the final authority for byte offsets and flags.

### 8.4 Four-context pipeline and final C11 semantics

Four contexts retain independent node outputs, operand histories and local epochs while sharing the graph and memory banks. Cross-context references are not supported. The five stages are memory issue, operand selection, relevance decision, gated arithmetic and commit. Context interleaving allows issue each clock after fill without revisiting the same context too soon; it does not remove per-context feedback latency.

| C11 opcode | Meaning | Key restrictions |
| --- | --- | --- |
| 10 | Interleaved context RUN | count 1–65,535; row/stride <2,048; context 0–3 |
| 11 | Four-clock-issue context control | Same work/arguments; not a fully serialized five-stage baseline |
| 12 | Read a context's node | Explicit context and node indices |
| 13 | Read a context's epoch | Explicit context index |
| 14 | Clear context histories/outputs | Queue must be empty; generation/caches change as documented |
| 15 | Diagnostic fill | Internal benchmark preparation, not external write bandwidth |

For uninterrupted sink runs, measured schedules follow `N+4` kernel clocks for opcode10 and `4N+1` for opcode11. Full evaluation does not itself create semantic publication. Every in-flight row reserves a FIFO credit; already issued rows drain before a partial stop returns. Context tag bytes occupy previously reserved reply locations; there is no independent job/row tag, so the host retains the run descriptor and interprets local epochs.

The direct v7 dense64 baseline took 258 clocks. C11 took 68 sink clocks or 80 across lossless queue resumptions, with all 64 output rows checked. The same-image control ratios across measured context cases were 3.25–3.999771×. Do not multiply unrelated v5/v6/v7/C11 maxima to advertise one application speedup.

### 8.5 C11 evidence and known implementation failure

Final C11 passed 34 Icarus/XSim suites, detected 23 deliberately unsafe variants, and passed source/resource/constant-route/frame checks before physical deployment. Final seed5 route estimated 50.65 MHz against 50 MHz. Mapped audit reports 19,804 registers, 45,020 LUT primitives, one clock domain, 32 RAM read ports, 16 candidate-enable groups and zero routing warnings. These are mapped counts, not measured power or placed slice occupancy.

Final physical audit classifies 30,311 full request/reply pairs separately from 100 lossless-client and 137 context-client reply-only frames. Do not claim request identity for a reply-only log. The memory diagnostic client checked 131,072 clean and 131,072 faulted words, detected 64/64 injected single-bit faults and recovered all 64. C11 is identified by bitstream SHA256 `4e6f30bc4d99197d231fc1b78d8afa2c5a25b0feae33d018a9e608731873e44f`.

The preceding C9 candidate passed simulations and routing but failed real suppression accounting: 1,972 instead of 1,984, reproduced around 15/16 active nodes. It was rejected and v7 restored. Its definitive physical root cause remains unresolved. C10 registered evaluation/suppression counts but missed 50 MHz. C11 retained that fix and hoisted per-run source-mode selection, then passed the physical campaigns. Passing C11 does not retrospectively prove why C9 failed.

Older `node-context-v8/PROTOCOL.md`, `WORKING.md` and candidate4/5 progress reports still contain 'v7 remains loaded' or 'physical result pending.' Those statements describe their checkpoint dates. The final C11 `POST-CAMPAIGN-AUDIT.json`, `context-results.json`, preprogram binding and later root-report entries supersede those progress statements. Their architectural/ABI details remain useful but must be checked against C11 source.

## 9. Attention transport, GPU reference and workflow experiments

Sources: [notification prototype](evidence/notification-stream-v1/README.md), [GPU reference](evidence/gpu-reference-v1/README.md), [workflow tooling](evidence/workflow-tools-v1/README.md).

### 9.1 Compact 32-bit attention word

The separate notification prototype proposes bit31 valid, bits30:24 application flags, bits23:16 event kind and bits15:0 producer-defined ID. Empty reads return zero; valid zero-payload is 0x80000000. A same-clock 16-entry FIFO supports empty bypass, held backpressure, full simultaneous pop/push and one accepted/delivered event per clock. A reference to detail storage requires ownership/versioning until acknowledgment; this is not implemented by the word format itself.

Evidence includes a 102,081-cycle dual-simulator campaign, six detected unsafe variants, five Rust tests, and a separate 18-case depth/seed sweep totaling 361,625 simulated cycles. These counts are simulation, not physical notifications. No PCIe interrupt, DMA, CDC integration or one-CPU-clock delivery is established. Reset deliberately discards queued events according to the module's reset contract.

### 9.2 Actual GPU work performed

`gpu-reference-v1` uses original Rust/PTX through the NVIDIA CUDA driver on the RTX3080Ti. It checks independent previous/new/mask/threshold records. Actual GPU execution passed 21,234,700 per-record comparisons across five batch sizes and four change densities; a deliberately wrong predicate was rejected. Nonmultiples of 256 check launch bounds.

Warmed million-record launch+synchronize observations were about 0.108–0.207 ms, while transfers were roughly 1.8–2 ms. Setup/JIT and first launch were slower. These are exploratory components under the recorded conditions, not a controlled CPU/GPU advantage or acceleration of the entire MCPU model. The tool does not run FPGA place-and-route on the GPU and is not wired into hardware acceptance. GPU VRAM as FPGA working memory or PCIe peer-to-peer access remains unimplemented.

### 9.3 Test workflow improvements

`workflow-tools-v1` provides bounded parallel simulation jobs, isolated snapshots, exclusive locks, hashing of source/fixtures/tool/library/runner and explicit result reuse. Sixteen runner/cache tests passed. Two independent core suites overlapped in 66.44 seconds under background routing; that is not a controlled sequential-versus-parallel speedup. A small notification case observed 2.28 seconds fresh and 0.62 seconds reused including hashing. A reused exact-input result is marked cached, not a fresh test. These workflow optimizations do not bypass hardware/timing gates.

## 10. Power, resource use and CPU comparisons

Sources: [power investigation](evidence/dirty-control-v3/POWER-INVESTIGATION.md), [CPU energy](evidence/dirty-control-v3/CPU-ENERGY.md), [optimized CPU comparison](evidence/stream-control-v4/CPU-COMPARISON.md).

No reliable FPGA board watts or joules have been measured. XADC supplies voltage/temperature telemetry, not intrinsic rail-current measurements. Examples near 27°C and VCCINT near 0.998 V establish those readings, not low power. Fan/regulator/peripheral loads contribute to whole-board consumption. Adapter nameplate ratings are not consumption measurements.

An unplaced, vectorless Vivado estimate reported 0.278 W on-chip, dynamic 0.116 W/static 0.162 W. It was **rejected as a reliable active-workload estimate** because of no activity trace, no routed interconnect, part/temperature assumptions and an excessive high-fanout-reset assumption warning. Never divide this rejected number into measured CPU package watts to claim efficiency.

Two trials each of native CPU dense/zero/update loops used Windows-exposed Intel package energy. Recorded loads were 4.18–5.60 W and idle phases 2.99–4.36 W. Only package PKG was used, not overlapping core/package totals. The counter's picowatt-hour conversion is `1 pWh = 3.6e-9 J`; a second value from the same provider agreed within 0.2%, validating conversion consistency rather than electrical calibration. Background work, drift, unlocked affinity/frequency and small repeat count limit attribution.

The six reported package-energy costs were approximately 0.4872/0.5412 mJ per dense job, 0.1578/0.1286 mJ per zero job and 0.1212/0.1363 mJ per addressed-update job across the two trials. Energy includes process launch/setup/reset/validation as recorded, unlike earlier compute-only timings. These are neither isolated thread energy nor whole-PC wall energy. No comparable FPGA measurement exists, so no FPGA/CPU energy-efficiency ratio is supported.

Resource claims must separate BRAM capacity, LUT primitive counts, placed slices, read-enable counts, frequency, switching and energy. Pipelining can increase activity per second even when it reduces time per job. The claim that GPIO rather than heat/compute is the main limiting resource has not been demonstrated. Laptop-idle benefits remain a motivation requiring real idle/wakeup/transfer and whole-system measurements.

## 11. Hardware, tools, files and physical assumptions

### 11.1 Board and host

| Item | Recorded identification or scope |
| --- | --- |
| FPGA board | Kintex-7 Base C-FMC / K7 Base C, vendor-listed XC7K325T-2FFG676 |
| JTAG-detected device | `xc7k325t_0` |
| JTAG target | Digilent `<serial>`, localhost hardware server 3121 |
| System clock | G22, nominal 50 MHz, ordinary logic at LVCMOS33 |
| UART legacy pins | B20 RX, C22 TX; debug/control at 115200 baud |
| Onboard oscillator source observed | D6/D5, consistent with nominal 156.25 MHz, divided fabric observation around 78.115 MHz after buffer correction |
| Selected host PCIe reference | K6/K5, IBUFDS_GTE2_X0Y1, nominal 100 MHz during startup |
| PCIe reset candidate/used input | A12; bank16 voltage assumptions reviewed, not arbitrary LVCMOS18 imported blindly |
| Board capabilities advertised | PCIe 2.0 x4 and 1 GB DDR3; neither is a measured application bandwidth result |
| Host | Intel Core i7-14700, MSI PRO Z790-A MAX WIFI / MS-7E07, RTX3080Ti, Windows 11 x64 |
| Installation | Directly installed several slots below GPU; exact physical slot-to-root-port mapping still uncertain |
| Current user-reported connection | Slot powered, JTAG attached; do not infer exact multi-supply isolation from successful operation |

The host motherboard specification identifies PCI_E3 as chipset-connected x4; PCI_E2/E4 are x1. This is documentary topology, not confirmation of which slot the user selected. Related-board constraints and native package pin legality do not prove this board revision's PCB continuity, polarity or power isolation.

The user mentioned a 24C02 EEPROM. That label is not evidence identifying the large SPI configuration flash or its programming algorithm. Do not select a boot-flash operation on that name. Original persistent flash was read and separately verified before approved writes.

The full exact-revision vendor schematic/download package was not successfully acquired and verified. Searches found a `Kintex7_BaseC_SCH.pdf` reference and a linked OneDrive archive; recorded anonymous attempts returned HTTP403/401. Reseller listings and related projects remain supporting clues. Their availability should be rechecked if needed, but a link is not the same as possession of the document.

Power documentation does not conclusively establish safe simultaneous DC-IN, USB and slot supply behavior for the exact revision. The original installation recommendation was powered-off insertion and slot power alone. The user subsequently attached JTAG and it has been used; that history does not justify an unqualified new instruction to attach additional power. Never hot-insert/remove or invent a power-jumper setting. New persistent writes, host restarts, BIOS changes or potentially disruptive port actions require their own scope review.

### 11.2 Toolchain and reproducibility locations

| Component | Recorded version or location |
| --- | --- |
| Vivado/XSim/JTAG/XSDB | AMD 2025.2, `C:\AMDDesignTools\2025.2\Vivado\bin` |
| Vendor flow limitation | Device synthesis/implementation licenses unavailable; IP generation, simulation and JTAG usable |
| Original Yosys | 0.63+173, revision `66306a8ca` |
| Legacy nextpnr/openXC7 | Revision `0eae9fb` in early framework builds |
| Early prjxray database | `a8fd3f462b6af16775babe5f938d257fc7e2a097` |
| Early nextpnr metadata | `0acd2cf0361009c24efee6af9851a92ae9afc0e7` |
| Windows build/test staging | `%TEMP%\mcpu-*` |
| Windows Python used for local helpers | `python.exe` |
| WSL distribution | Ubuntu; `/opt/mcpu-*` isolated experiment folders |
| Simulation/synthesis tools | `/root/.apio/packages/oss-cad-suite/bin` |
| Legacy assembly tools | `/root/.apio/packages/openxc7/bin` |
| Frame database | `/opt/mcpu-toolchain-source/prjxray-db/kintex7` |
| Newer router base revision | `f6504d2913b10157c8e45eb9f6c4b5916d67ee23` |
| Isolated corrected router | `/opt/mcpu-gtgref-tool-fix/build/nextpnr-himbaechel` |
| Corrected binary SHA256 | `0568e606fc8643f6478f3c52480fdba66300b405963ed1f31307d7140efba884` |

Local execution is preferable to launching executables from the network share; earlier UNC launch stalls are recorded. WSL and Windows paths name different filesystems and need explicit verified copies. Do not assume a cached build, a copied script name, or a relative working directory identifies the tested artifact. Preserve source/tool/constraint/fixture hashes and final result markers.

The project root contains authoritative source/report exports and backups. Temporary Windows and Linux folders can contain the actual detailed build cache. Some private vendor interfaces/generated AMD sources remain intentionally excluded from an open distribution. Reproducing those builds may require the legitimate local AMD installation and pinned dependencies, not just a source checkout.

## 12. PCIe application interface: built contracts, missing physical milestone

Sources: [mailbox and endpoint integration](evidence/pcie-bringup-v1/README.md) and [native Linux adapter](evidence/pcie-linux-host-v1/README.md).

### 12.1 Control mailbox, not DMA

The full integration path connects C11 to a 32-bit AXI-Lite mailbox and PCIe TLP bridge. It supports one exclusive command owner, independently buffered address/data channels, byte strobes, immutable multiword results and exact sequence acknowledgment. A level `attention` remains pending until acknowledged; it is not an MSI implementation. Simultaneous UART and PCIe engine ownership requires arbitration, which must not be silently assumed.

| BAR byte offset | Meaning |
| --- | --- |
| 0x000 | MCP1 magic, numeric 0x3150434d |
| 0x004 | Register ABI1 |
| 0x008 | busy / response-pending / engine-ready bits |
| 0x00c | Most recently accepted 32-bit sequence |
| 0x010 | Captured 8-bit native status |
| 0x020 | Staged opcode and flags |
| 0x024–0x030 | Four argument words |
| 0x034 | Submit exact sequence with full strobes |
| 0x038 | Acknowledge pending exact sequence with full strobes |
| 0x100–0x19c | Frozen 158-byte native snapshot padded to 160 bytes |

This register snapshot is not a complete UART packet: CRC and some metadata live elsewhere. Reset quarantines an already issued command, lets the engine finish, and discards the abandoned completion rather than blindly resubmitting. It does not reset retained engine state. Native host I/O needs aligned ordered volatile accesses, ownership and the correct ABI; ordinary cached RAM accesses are not a substitute.

The bridge restricts control requests to single DWORD transfers, preserves write strobes and returns appropriate unsupported-read completion behavior. Posted write errors cannot necessarily be reported via a completion, so software verifies status/sequence. There is no bulk streaming/DMA/host-memory bus mastering or delivered interrupt in the validated contract.

### 12.2 What digital tests establish

Mailbox simulation replayed primary and context fixtures in Icarus and XSim with full snapshot comparison, skewed AW/W, response backpressure, invalid ACKs, reset quarantine and error cases. Five deliberately faulty adapter variants were detected; seven Rust tests passed in the initial client. TLP-boundary tests added all write-strobe masks, tag wrap, unsupported lengths, invalid reads and output stalls. They excluded the analog PHY/link; later nonharmonic/reset/CDC work must be assessed by its exact receipt, not assumed from an earlier mailbox test.

A combinational-emission problem initially stalled simulators; a per-target `always_comb` emitter passed 10,170 comparison points under the declared equivalence boundary. That does not prove the engine internals or physical netlist. Initial synthesis attempts failed vendor dependencies/license gates and were not accepted despite misleading exploratory PASS text. The eventual hybrid frontend preserved native primitives and mapped the endpoint without falsely claiming successful commercial implementation.

### 12.3 Host access remains unvalidated on the physical endpoint

The Rust RegisterIo client and native Linux BAR adapter exist. The latter checks vendor/device/class/BAR geometry, requires no bound driver, uses an exclusive advisory lock and ordered accesses, and was tested on synthetic files. Eleven native Linux tests cover bounds, ownership, enable-reference cleanup and timeout/no-resubmit. WSL executing those tests is not Windows passing through the physical card.

There is no working Windows kernel BAR driver installed for this project and no physical BAR identity/command exchange. Do not bind an arbitrary generic physical-memory driver or enable bus mastering to force progress. First establish physical link/enumeration, then validate identity and one command/ACK, then full functional workloads, then transfer-aware application timing.

## 13. Persistent boot state and recovery

Source: [approved boot/write/readback receipt](evidence/pcie-mcpu-gen1-x1-v1/hardware/approved-spi-boot/RESULT.json).

The original factory flash was read twice over JTAG and the full 32 MiB reads matched SHA256 `c5703edc29b2efb35fafc551d0294443561adba5baafad6e7526ed4448105665`. The approved Gen1 x1 full-MCPU boot deployment later programmed and verified the persistent SPI image. Full expected readback SHA256 is `ce1ec1f548125b70cf6928680897b06a86d8da85b0d35084520df8ca718ae128`.

JTAG-triggered Master-SPI boot passed DONE/CRC/ID/fallback and monitor checks. The command took 36.439 seconds; this is not a precise independently measured cold-power configuration time. C11 was then restored to volatile SRAM and 3,969 recovery commands passed (1,281 counter-transition, 1,599 primary, 1,089 context). Neither that boot test nor file packaging proved slot enumeration.

Original flash archives are private recovery assets. Locations include `backups/boot-flash-readonly-20261029T075230Z` and `backups/approved-gen1-flash-20261030T071807Z`. Loading C11, V24 or V25 into SRAM is **not** a flash rollback. Restoring factory persistence requires the full saved bytes, reviewed programming procedure and readback verification. No new persistent write is implied by 'continue' or by this documentation task.

Statements such as 'flash unchanged' in November diagnostics mean unchanged **during those operations**, not that factory flash was never modified. Cold power loss can replace the diagnostic with the older approved full Gen1 image; inspect actual current identity before deciding which host tool to use.

## 14. PCIe bring-up: chronological findings and failed hypotheses

Sources: [V14 findings](evidence/pcie-refclk-fabric-v14/REPORT.md), [V15 report](evidence/pcie-gen1-x4-v15/REPORT.md), [V24 warm-startup result](evidence/pcie-gen1-x4-v24-selector-fix/WARM-STARTUP-RESULT.json).

| Stage | Observation/change | Outcome and valid inference |
| --- | --- | --- |
| Full Gen2 integration | Original PIPE requirement 250 MHz and difficult dedicated clock routing | Some builds failed setup/routing; no link inference from failed offline build |
| Full Gen1 x1 | Reduced required PIPE rate to125 MHz, MCPU stayed50 MHz | Accepted offline/persistent image; still no Windows enumeration |
| Reference-index/startup investigations | Local host ref on K6/K5 selected; independent SYS50 startup and JTAG observers | Startup can produce transceiver lock; ordinary post-program zero clock did not prove bad slot wiring |
| V7 integer MMCM | Integer10/8 output scheme at125 MHz instead of fractional variant | Controlled clocking hypothesis; not a demonstrated link fix |
| V8/V9 minimal histories | Retain reset/clock/LTSSM history before observation clocks stop | Better evidence; still no valid receive/link |
| V10/V11/V12 OOB controls | Observe OOB behavior and supply stable independent50 MHz | Testable OOB correction; link still down |
| V13 receive observer | PIPE-domain event retention and direct-ref counter | Some direct-ref zeros contradicted other running clocks; instrumentation suspect |
| V14 GTE2 buffer flag repair | Guarded removal of incorrect mixed fabric/reference IN_USE flag | Physical reference observability improved; PCIe still failed |
| V15 Gen1 x4 | Four lanes and coherent P1 receiver-detect witness | All four detected receiver present; no RXVALID or RX active; width alone insufficient |
| V16 RXOOB 6→2 | Exact four-channel threshold-bit experiment motivated by AMD case | Same failure after restart; hypothesis rejected for tested image |
| V17R4 independent PCS control | Adjacent quad, onboard ref, native user clock | Passed three independent clean/inject/clean initializations; not PCIe-quad/analog proof |
| V18/V18R2 neighboring reference | Move PCS test to lane0 with onboard clock from adjacent quad | No CPLL lock; wrong north direction corrected to south, still no usable reference |
| V19–V22 internal test reference | Fabric GTGREF clock, native loss monitor, selector-preservation fix | Buffer100 MHz observed but CPLL no lock; not lane0 data-path condemnation |
| V23 corrected south reference | Actual driven selector101 preserved | Still no CPLL lock; no data test completed |
| V24 corrected endpoint selectors | Driven010 for four CPLLs and QPLL | Offline and readout checks pass; warm-startup link failure persists |
| V25 local host-reference PCS | Original lane0, driven010, inhibit external TX | Loaded/identity-checked; startup PRBS result pending |

### 14.1 Confirmed clock-buffer/instrumentation defect

The old writer always emitted IBUFDS_GTE2.IN_USE, unlike the reviewed newer behavior for fabric use. A guarded normalizer removed the one selected erroneous feature in V14 while preserving RTL, netlist and route. Serialized comparison found exactly one non-ECC bit changed (plus its ECC consequences). An input-only scanner A/B comparison changed four such flags and, on the same boot, went from no observed source to an onboard oscillator consistent with156.25 MHz. A later actual PCIe startup saw the divided reference around50 MHz where the earlier observer saw zero.

This was real progress: the old direct-clock measurement was wrong. The correction improved instrumentation and clock delivery to fabric; it did not establish the external PCIe link. Nineteen normalizer tests and assembly replay distinguish supported clear-only cases from ambiguous/unsupported cases.

### 14.2 Retained startup evidence: V15, V16 and V24

| Candidate | Valid snapshots | Nominal MMCM-lock duration | Receiver present | Receive activity/link |
| --- | --- | --- | --- | --- |
| V15 Gen1 x4 | 48/48 | 4.63154582 s | All four lanes | No RXVALID, no exit from electrical idle, no endpoint |
| V16 RXOOB experiment | 48/48 in recorded restart | About4.6033 s | All four lanes | Same unresolved receive/link failure |
| V24 selector-preserving x4 | 48/48 | 4.58565434 s | All four lanes | Same unresolved receive/link failure |

V24 recorded 4,585 approximately100 MHz reference and125 MHz PIPE windows; RX observation retained zero valid cycles and zero electrical-idle-low cycles. Final raw LTSSM was0x08 after0x06, not operational L0. Windows had no present VEN_10EE endpoint. The measured sequence is reference/PIPE activity, unsuccessful training, then loss of observed clock activity. **Who stopped the clock and why is not established.** Do not assert that clock loss alone caused the original failure rather than followed it.

A coherent qualified receiver-detect context proves the local PHY reported far-end termination during the detector operation. It does not prove bidirectional training packets, TX eye quality, RX signal integrity, correct board lane wiring, or healthy partner behavior. A disconnected-looking application endpoint can therefore coexist with four positive detector reports.

Loss detector flags and CPLLLOCK/reset-done observations must be interpreted in their source clock domains. A stopped clock can freeze a previous 'locked' or 'done' value. Later independent clock history is stronger evidence of continuing activity than a stale lock bit. Multi-domain observations are not an atomic analog trace unless explicitly captured as such.

### 14.3 Serialized settings and electrical controls audited

V24 passed exact site/pad, required setup, five driven selectors, dedicated MMCM-to-BUFG path and selected receiver/core serialization gates. The expanded four-lane audit later checked 684 boolean/direct numeric GTX fields, two length-minus-one encodings and selected transmit settings. Four deliberate drive-mode bit flips were rejected. TXINHIBIT, TXDIFFPD, loopback and other constant control settings were traced; PIPE drive mode, TXUSR selection, disabled TX buffer and drive-control12 matched source intent.

Two apparent sequence-length mismatches were intentional minus-one encodings, not bugs. Many other encoded parameters and analog behavior remain outside that direct-field audit. A parsed-default comparison found178 AMD-library parameter declarations; all configurable declarations found were explicitly supplied, with LOC a placement attribute. This does not prove every possible vendor parameter parsing form or every serialization rule correct. An external Artix/GTP defaults bug was a useful hypothesis, but no matching omitted-default repair was established for this Kintex/GTX design.

The newer route export uses different pip/wire naming. A legacy text-graph checker initially failed to find clock paths. A direct canonical-pip audit resolved actual source/destination wires and proved the four required dedicated paths, bound to the routed-file hash. Requirements were not relaxed to hide general IMUX/FAN detours. Tool representation differences and genuine physical-route defects must be distinguished.

## 15. Independent transceiver tests and scoped compiler correction

Sources: [R4 physical control](evidence/gtx-selftest-v17-r4/REPORT.md), [V21 loss witnesses](evidence/gtx-selftest-v21/REPORT.md), [selector defect](evidence/gtx-selftest-v22/REPORT.md), [V23 negative result](evidence/gtx-selftest-v23/REPORT.md).

### 15.1 Passing control, with its exact limits

V17R4 uses GTX_X0Y4 in the neighboring quad with its local onboard156.25 MHz source on D6/D5, native TXOUTCLK125 MHz and near-end PCS parallel loopback001. TXINHIBIT remains1. Its earlier PMA attempts lacked the deliberate-error response and were not accepted. R3's PCS test responded to injected errors but had38,303 initial clean and43,772 final clean error cycles; moving from independent oscillator-derived user clock to native TXOUTCLK removed those errors in R4.

Three independent R4 loads each produced:

| Check | Per-test result |
| --- | --- |
| First clean window | 8,388,608 cycles, zero error cycles |
| Deliberately injected error window | Nonzero error cycles; known record8,388,593 |
| Final clean window | Zero error cycles |
| Sequencer cycle total | 41,943,041 |
| Health | Locks/reset completion, no observed test-time lock loss |

Twelve snapshots per initialization were valid;36 snapshots are not36 independent tests. The same logical control also passed with a newer-tool revision, proving that tool could implement that tested configuration. The test checks an internal parallel PCS path, not serial PMA, analog BER, board traces, original PCIe lane0, interoperability or useful application bandwidth. TXINHIBIT is the actual enforced external-transmit control; a reserved high-impedance attribute is not treated as an independent electrical safety guarantee.

### 15.2 Failed reference paths on original lane0

V18 mistakenly selected north-reference011 for a source quad above the destination. V18R2 corrected to south-reference101 per the reviewed clock direction, but still did not lock. V19 used the internal-testing GTGREFCLK path driven from an MMCM-generated100 MHz source. A scoped router correction allowed a real BUFG/BUFGCTRL source on that special internal-test input while continuing to reject fabric drivers on dedicated GTREFCLK pins.

V20's independent Gray-counter monitor observed100,000 reference-buffer edges per nominal millisecond with no user clock. Adding two local reference-enable bits in a controlled exact-two-bit A/B did not resolve it. V21 reported native reference lost=1, feedback lost=0 and CPLL lock=0 despite the active buffer clock. These observations locate that test's failure after clock generation, before meaningful PRBS operation. They do not show the original PCIe host-clock failure has the same cause; the original endpoint did lock during startup.

### 15.3 Concrete selector-preservation defect

The newer compiler's reference-clock classifier matched the substring REFCLK. It consequently treated `CPLLREFCLKSEL` and `QPLLREFCLKSEL` **control bits** as hardwired reference-clock ports and disconnected their constant drivers. Prior routed exports contained synthetic undriven selector bits. This is a logical-preservation defect even though some local-reference configurations happened to work.

The isolated correction excludes REFCLKSEL control ports from hardwired-clock disconnection. Packing integration tests preserve001,010,101,111 and verify actual constant drivers. V22's111 and V23's101 were verified driven after route. V24 verifies all four CPLL selectors and the QPLL selector driven010. No successful link repair follows: V22 still lacked PLL reference/lock, V23 still failed CPLL lock, and V24's startup receive/link failure persisted.

The patch also narrowly retains the internal-test GTGREFCLK fabric route only for real BUFG/BUFGCTRL drivers. Tied-off behavior and rejection of fabric-driven dedicated reference inputs are regression-tested. Legacy BEL constraints are translated to equivalent physical LOC sites for the newer router. Only statically unselected constant-zero north/south COMMON references are omitted under explicit selector guards; this workaround is not a blanket permission to disconnect arbitrary hard-block pins.

Canonical patch records: `tools/gtgref-packer-evaluation/revision3-selector-controls`, with earlier revisions preserved. Isolated source: `/opt/mcpu-gtgref-tool-fix/source`. Base revision is the f6504d… hash in section11; current binary0568e606… is distinct from previous tested revisions. The patched `pack_io.cc` hash is `27dab1d2e6fcf52166149ee9bb31ce934240e1cf339c707b71538089c75879d3`. Upstream/production installations were not silently overwritten.

## 16. V25: pending experiment and correct interpretation

Sources: [V25 report](evidence/gtx-selftest-v25-local-host-ref/REPORT.md), [qualification](evidence/gtx-selftest-v25-local-host-ref/QUALIFICATION.json), [startup readiness](evidence/gtx-selftest-v25-local-host-ref/STARTUP-READY.json).

V25 tests the original lane0 GTX_X0Y3 with **its local host100 MHz input on K6/K5**, driven selector010, CPLL5×5 and output divider2. Native TXOUTCLK provides nominal125 MHz user clock. Near-end PCS001, TXINHIBIT1, input-only board pads and no PCIe hard block keep the experiment narrowly about internal PCS behavior. It deliberately will not enumerate.

The test waits for readiness, executes settling, clean, injected-error, settling and final clean phases, then freezes counts. Independent SYS50 heartbeat and JTAG remain readable after host reference stops. Sequencer simulation additionally stops the user clock and verifies retained counts plus continuing system time. Decoder tests reject wrong version, nonzero reserved bits and clean-window errors, and distinguish completed historical result from current lock flags.

Two relevant decoder fields are:

- `internal_prbs_pass`: strict test-history conditions plus present ready/lock/reset status.
- `completed_window_pass`: finished, no detected test-time lock loss, clean_cycles=8,388,608, clean_errors=0, injected_errors>0, final_clean_errors=0 and total_test_cycles=41,943,041. Current stopped-clock health alone does not erase a completed historical window.

Source hash, setup/site/selector/inhibit/clock-chain checks and2,812,850 offline frame-word checks passed. Required actual targets are SYS50 and native user125; higher reported Fmax values are not physical clock claims. The route completed in99.9 seconds. Initial packet-version expectation and relative IBUF feature-index mistakes were caught and corrected before programming; successful tests were rerun.

The initial physical read produced12 valid frames, zero invalid, advancing heartbeat, MMCM locked but no CPLL/user-run progress because the host reference was absent. This is instrumentation readiness, **not completed PRBS success**. No V25 startup result existed in the saved records reviewed for this manuscript.

If V25 later passes after a retained-image startup, it establishes the limited internal PCS test on original lane0 with its local reference. It does not prove buffer-bypass PCIe mode, transmitter phase alignment, external RX/TX, PMA BER or the complete endpoint. If it fails, first determine whether clocks arrived, reset/readiness happened and a complete phase sequence was possible. Do not infer damaged hardware from zero counters.

## 17. Failed hypotheses and validation lessons not to lose

The following failures are part of the evidence, not embarrassing details to remove from a handoff:

| Failure or correction | Consequence for future work |
| --- | --- |
| Early VIO/commercial synthesis license blocked | Use available tools honestly; do not count an IP-generation success as implementation |
| Router returned0 despite failed frequency | Require final per-domain timing JSON gates, not exit code alone |
| First v5 fixture parser used wrong byte order and skipped transactions | Require exact expected command counts as well as a PASS string |
| XSim emitted fatal assertions but returned0 in context candidate4 | Reject Fatal text and require exact suite completion markers; isolate simulator libraries |
| C9 passed simulation and route but failed physical counters | Finite simulated/model equivalence is insufficient to assert physical acceptance |
| Various context candidates congested or missed50 MHz | Archive failure type; nonconvergence, timeout, placement and final setup failure are different |
| C11 seed3 missed50 MHz at49.82; seed5 passed50.65 | Seed/layout changes can alter timing; do not relax target silently |
| A strengthened deployment script hash no longer matched its manifest | Stop, preserve old binding and review exact change before rebinding; do not remove hash checks |
| A negative test landed in the production fixture manifest | Separate deliberate-fault inputs; regenerate and verify bindings |
| v7 stale-held-state fault escaped dense-only tests | Add queue-stop/source-switch cases; dense throughput tests are not sufficient for cache validity |
| Missing decode-history dependency interrupted a physical load | Import decoders before hardware access; first failed load restored previous candidate |
| PowerShell produced UTF16 logs while decoder assumed UTF8 | Detect BOM/encoding; preserve raw bytes instead of rewriting evidence |
| Direct reference observer reported0 despite other live clocks | Audit measurement path and tool encoding before declaring clock absent |
| Wrong north/south reference direction in V18 | Verify dedicated transceiver direction conventions; routing success alone is not clock proof |
| PMA/PCS self-test initially had no error-injection response | A clean zero count without a positive control is inconclusive |
| Independent user/reference clocks produced clean PRBS errors | Native-clock control repaired that self-test; do not transfer the cause to the PCIe failure |
| Extra reference-enable bits did not fix internal test clock | Preserve as negative A/B, not a production setting recommendation |
| REFCLK substring handling dropped selector controls | Audit real drivers on hard-block control pins, not just source constants |
| Corrected selectors still did not establish external PCIe | A genuine compiler defect can coexist with another independent blocker |
| Windows rescan denied access | It was not a completed hardware recovery attempt; administrator execution remains untested |

Structural audits, frame comparisons and formal submodule proofs can all pass while a physical interface fails. The practical standard is accumulated, scoped evidence, with negative controls and measurements targeted to the remaining ambiguity. Avoid describing any finite campaign as 'ironclad' or universal correctness.

The long compile/routing delays are predominantly CPU-side EDA work on the development computer; they are not the FPGA executing the application. More host CPU/RAM can help portions of synthesis, independent simulations and routing, but serial algorithms, congestion and memory behavior limit scaling. No GPU place-and-route acceleration was implemented. Additional unconstrained reruns are not a substitute for a failing-path diagnosis.

## 18. Open questions and research priorities

### 18.1 Highest-priority unresolved engineering questions

1. Does original lane0 pass the local-host-reference internal PCS test during a retained-image startup? Read V25 results before replacing the image.
2. Can an elevated, safely scoped host action restore the reference/training window without Windows restart? First prove actual root-port mapping and collateral devices. A basic scan has only been denied so far.
3. If the internal test passes, which additional PCIe-mode functions remain unproven: buffer bypass/phase alignment, encoded training transmission, RX OOB/CDR, physical lanes, host partner behavior? Choose one independent test rather than changing many analog attributes together.
4. Is the board's exact-revision schematic or working reference bitstream obtainable and legitimately usable? The current pin evidence and compiler database are not independent PCB verification.
5. Can external memory be integrated reliably? DDR3 initialization, calibration and memory controller behavior have not been implemented, despite the earlier roadmap placing DDR3 before PCIe. Do not report that intermediate step as complete.
6. Once enumeration works, can the actual BAR contract exchange commands and snapshots safely through a supported host backend? DMA is a separate later milestone.

### 18.2 Framework questions after link bring-up

- What realistic input distribution produces persistent, useful temporal sparsity after noise, transformations and policy changes?
- Which dependencies must be invalidated when host policy, graph generation, source interpretation or model weights change?
- How should concurrent producers, DMA and the CPU share retained memory and acknowledge detail buffers?
- What is the latency budget for a useful reaction, including queues, graph depth, transfers, interrupt/polling and CPU scheduling?
- When do dense updates justify fallback to ordinary recomputation or a different node graph? A policy needs measurement and correctness tests; adaptive switching is not an existing result.
- How much area, dynamic switching and verification cost does programmable routing add relative to a specialized filter or an optimized MCU/CPU implementation?
- Can a stable user-facing programming model preserve these semantics while allowing later external/custom backends? A general graph compiler or learned policy remains future work.

These are engineering/research priorities, not claims of novel unoccupied territory. Incremental computation, event-driven dataflow, change-based neural inference, programmable I/O and FPGA streaming are existing fields. The potential distinct contribution is a useful, reproducible programming/state/transport contract and demonstrated application benefit, not merely using comparators and registers.

## 19. Recommended continuation sequence

This sequence is advisory. It does not authorize new flash writes, host restarts, BIOS changes, unknown-pin driving or disruptive resets.

### 19.1 Resume without destroying evidence

1. Read `CURRENT-STATUS.md`, this review's evidence cutoff, latest saved receipts and actual boot time. Check whether the user restarted or power-cycled since V25 was loaded.
2. Inspect `%TEMP%\mcpu-gtx-selftest-v25-local-host-ref` for `automatic-read-*`, `read-*-receipt.json` and `STARTUP-READY.json`. Preserve/hash these before modification. Startup records are read-only evidence; a successful collector receipt is not itself a PRBS pass.
3. If V25 is still running, use only its matching decoder/collector to inspect retained results. Do not program a new image just to 'check status.' If image identity is uncertain, stop assuming the version and use the recorded load/boot evidence.
4. Examine `completed_window_pass`, exact counters, injected-error response and clock/readiness flags. Distinguish not-started, incomplete, test-time loss, clean-error failure and completed clean/injected/clean success.
5. If startup clocks never occurred, choose between a precisely scoped, reviewed host recovery action and an explicitly approved user warm restart. Do not repeatedly request identical restarts without a changed, discriminating experiment.

A read-only V25 collector exists at the following path; invoking it writes local log files and accesses JTAG but does not program FPGA SRAM or SPI:

```text
%TEMP%\mcpu-gtx-selftest-v25-local-host-ref\collect-readonly.ps1
```

### 19.2 If a new bitstream becomes necessary

Preserve the current source, logs and running-image recovery file. Specify the hypothesis and expected observable before editing. Build in an isolated version folder; bind tool/source/constraints and tests. Require functional positive/negative controls, every required setup target, physical site/pad/clock route checks and assembled frame/selected setting checks. Verify the candidate and rollback hashes before touching hardware. Collect initial identity/heartbeat, then exact physical acceptance measurements. Restore the reviewed prior image on failure and verify restoration markers/status. Program only volatile SRAM unless persistent programming has separate explicit authorization.

Normalizers must be narrowly guarded, record exact feature changes and preserve unrelated bytes. Do not insert a hard-block feature simply because it makes a tool quiet. A source-level boolean or a legal routed port is not enough; audit serialized bits and real drivers where the open flow is incomplete.

### 19.3 End-to-end CPU-enhancement proof after transport works

The useful comparison is a well-optimized CPU-only application against CPU plus MCPU with the same external input, semantics, correctness and output completeness. Include acquisition, initial load, configuration, invalidation, transfer, polling/interrupt cost, batching, queue drain and CPU finishing work. Let the CPU baseline use masks, dirty lists, vectorization, caching and analytical shortcuts where valid. Do not count as saved CPU work a cost that would already be eliminated in good software.

Test sparse, bursty and dense controls; dependent updates; program/mode changes; overload; cancellation/recovery; small batches and large enough state to expose memory behavior. Measure:

| Metric | Required interpretation |
| --- | --- |
| Application wall time / throughput | Start at real input availability and end at required result delivery |
| CPU time and utilization | Separate wall latency from CPU work actually saved |
| Response latency | Median, tails and worst observed, not just average throughput |
| Correctness | Independent application oracle, including invalidation and event order |
| Input/output bytes | Actual link traffic; logical masks alone are not compressed wire bytes |
| Whole-board/system energy | Comparable intervals and instrumentation, including idle/static cost |
| Resource use | State capacity, LUT/BRAM, queue occupancy, memory traffic and host buffers |
| Failure recovery | Dropped/duplicated events, reset ownership, bounded partial completion |

Useful workloads might include a controlled sensor/state stream, dependency-aware memory statistics, or temporally coherent inference. Natural SLAM or large-model training would require a substantially larger semantic/benchmark project; choose them only when their correctness and transfer boundaries are explicit.

## 20. Reproducibility, provenance and licensing

### 20.1 Canonical record precedence

The source-bound final physical receipt for a specific hash outranks an older narrative 'pending' statement. Final route timing outranks placement estimates. A newer report is not automatically authoritative if it describes a different image or workload. Use date, scope, artifact hash and acceptance phase together. Preserve failed source revisions and raw records rather than rewriting their historical text.

Important stale-report examples include the project-root README pointing to v7 despite later accepted C11, candidate4/5 v8 progress notes preceding C11, and V22's canonical pre-load REPORT still saying hardware pending although its physical backup records a failed PLL test. This review incorporates the later receipts and explicitly keeps those older reports as history.

### 20.2 Source and data provenance

The UCI digit archive hash is `0d7b054fea010270e9b3f06411c654c5e59547732ad626381980baffe0a23fb0`; dataset attribution/CC BY4.0 records are preserved. Original Rust/Verilog/Python/PTX work is distinct from pinned dependencies. LitePCIe-derived files retain BSD-2-Clause notices, and other project dependency/license files must be read before redistribution.

AMD-generated core sources and private native interface declarations were used locally under the installed tool environment. That does not make the mixed image entirely open-source licensed or grant redistribution rights for vendor code/bitstreams. Original project distribution licensing remains undecided. Exact flash backups can contain vendor material and board-specific data; retain privately rather than publishing the entire project blindly.

This review copies reports and selected evidence, not external vendor implementation source or full flash bytes. Some derivative parameter/default analysis files contain derived factual values and source hashes; they are not a transfer of vendor simulation bodies. Verify licenses before importing a working third-party endpoint, even if online source is visible.

### 20.3 Build and test discipline

Use the matching Rust crate, recorded release/compiler target and documented workers for other languages. Run meaningful unit/semantic tests, formatting and strict Clippy when changing host/core code; document actual platform validation. Windows host success does not imply macOS/Linux device operation. The separate Linux adapter has synthetic native Linux validation, not a physical endpoint result.

Use isolated simulator working libraries to prevent cross-build contamination. Require expected counts and positive markers, reject fatal/error text, and distinguish cached exact-input checks from fresh executions. Do not install arbitrary drivers or alter security policy for convenience. Use bounded jobs/watchdogs and take breaks during unavoidable routing waits. Preserved bitstreams and hashes are more precise than trying to reproduce training or placement from a seed alone.

## 21. Evidence map and numerical appendices

The copied source snapshots are under `evidence/`, preserving their paths relative to the FPGA root. The manifest records original absolute source paths as well as snapshot paths. Copied source bytes are preserved exactly, including historical encoding problems; the main review uses clean UTF-8. Do not edit evidence snapshots to repair the original project's prose.

| Topic | Primary original evidence location |
| --- | --- |
| Original prefilter physical runs and all20 normal pairs | `backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/artifacts` |
| Early streaming, formal, UART and decoder campaigns | Same backup's `mcpu/stream-v2/audit` and `Papers/01..11` reports |
| Two original research papers | `Papers/Research-Paper-01-Stateful-Prefiltering.*`, `Research-Paper-02-Exact-Delta-Inference.*` |
| Classifier training/model/physical records | `incremental-ml-v1/model`, `artifacts/physical-summary.json`, `logs/physical-tests.log` |
| CPU comparison history | Grid/banked/stream RESULTS, stream CPU-COMPARISON, node-speed v6 RESULTS |
| Power telemetry and rejected estimate | `dirty-control-v3/POWER-INVESTIGATION.md`, `CPU-ENERGY.md`, `power/` |
| General node graph and protocol | `node-fabric-v5/ARCHITECTURE.md`, `PROTOCOL.md`, `RESULTS.md` |
| Source reuse and prefetch | `node-speed-v6`, `node-prefetch-v7` source/results/artifacts |
| Final application acceptance | `node-context-v8/candidate11/artifacts/POST-CAMPAIGN-AUDIT.json` |
| Final context measurements | `node-context-v8/candidate11/artifacts/context-results.json`, `context-measurements.csv` |
| C11 deployable recovery snapshot | `backups/validated-c11-before-pcie-20261029T002130Z` |
| Attention and GPU prototype scope | `notification-stream-v1`, `gpu-reference-v1` |
| PCIe mailbox, reset and TLP/CDC tests | `pcie-bringup-v1` |
| Persistent image and full readback | `pcie-mcpu-gen1-x1-v1/hardware/approved-spi-boot/RESULT.json` |
| Native Linux control client | `pcie-linux-host-v1` |
| Confirmed fabric clock-observation correction | `pcie-refclk-fabric-v14`, `refclock-scan-fabric-v2` |
| Four-lane receiver-detect and first coherent contexts | `pcie-gen1-x4-v15`, V16/V24 warm-startup receipts |
| Passing three-load internal PCS control | `gtx-selftest-v17-r4/THREE-LOAD-RESULTS.json` |
| Corrected tool regression control | `gtx-newtool-control/PHYSICAL-NEWTOOL-CONTROL.json` |
| Failed internal-reference tests and loss flags | `gtx-selftest-v19` through `v23`, including V22 physical backup |
| Corrected selector source/tests | `tools/gtgref-packer-evaluation/revision3-selector-controls` |
| Expanded transmitter and omitted-default audits | `backups/pcie-v24-extended-audit-20261108` |
| Latest V24 startup result | `pcie-gen1-x4-v24-selector-fix/WARM-STARTUP-RESULT.json` |
| Current V25 readiness/recovery | `gtx-selftest-v25-local-host-ref`, its startup-ready backup and current temporary stage |
| Denied Windows rescan | Latest stage `rescan-20261108-015605*`; snapshot in this review's `evidence/session-v25/` |

`data/Key-Measurements.csv` and `data/Artifact-Identities.csv` summarize ratios/identities with explicit boundaries. Original per-run CSVs and JSON remain copied under their evidence paths when selected; they are not replaced by this summary. `data/Evidence-Coverage.json` and `data/Inventory-Scope.json` state collection scope and omissions. A project file-name/size inventory is not a content hash of all source, bitstreams and raw logs.

### 21.1 Selected artifact identities

| Artifact | SHA256 |
| --- | --- |
| Early synthetic counter image | `b2b23e593b9dbb16639e1a9f0163ed6629da300779b1853614066d527b9f635b` |
| Full payload streaming image | `fc0f3a16b712f5b2652bb6bc072ed48f02a43ab1a1175d9d8376a9761489298f` |
| Autonomous18× pipeline | `19a1f4d631947c272b2ae38289f8483cf2d4d3533dab2dd4960a2baf7fb427d6` |
| Fixed integer classifier | `bae6c423cb7edb3eed4ccdeeeea22c3da1ce4dafe63449a75039703011045f35` |
| Programmable v5 | `b80e6de8dc25536535a039ba725c634b5a29a99bede0b9c2b88c076556bc6975` |
| Prefetch v7 | `b7e3d9e2985d2c87d5bcf908ba3d1c621f8fa6373b73fd16131a4e308e7cd57e` |
| Validated C11 application | `4e6f30bc4d99197d231fc1b78d8afa2c5a25b0feae33d018a9e608731873e44f` |
| V16 diagnostic rollback | `3a8e3cd42a86a25ab46cabf214dfb45d2de952dfb126662b068e8df076e6b37e` |
| Passing V17R4 adjacent-quad PCS | `ca5325c343be797cfda5b65130b8d38e8818019a60760aac2d487d328baf1313` |
| Passing newer-tool control | `76a5fc2f2157ea3c6609c3ba4d917264985cdad1572d8c34a9cfb95088aad2b7` |
| V24 selector-preserving endpoint | `3125fde53fdf6dd0041d825625143de3bf722dc950379ea3798d780da2c4183e` |
| V25 local-host-reference PCS | `4999a21446dfd2661f85795e775de318f462ff4f3e23b5992da06a485156eb73` |

Use manifest-bound files as well as these printed hashes. A hash in prose does not prove that a currently connected device is running it. Some earlier tools do not embed an artifact revision in the packet protocol; V24 intentionally retains V15/V10/V11/V13 packet layouts, with image identity supplied by load receipt and hash.

## 22. References and literature context

These sources are included as the project's previously consulted primary references and reproducibility leads. This manuscript is primarily a synthesis of local recorded experiments; it does not reproduce external benchmark results or claim new verification of every remote download on the preparation date.

- McSherry et al., *Differential Dataflow*, CIDR2013: [primary paper](https://www.cidrdb.org/cidr2013/Papers/CIDR13_Paper111.pdf). Context for update-driven computation; not implemented wholesale here.
- Cavigelli, Degen and Benini, *CBinfer: Change-Based Inference for Convolutional Neural Networks on Video Data*: [manuscript](https://arxiv.org/abs/1704.04313).
- Parger et al., *DeltaCNN*, CVPR2022: [primary publication](https://openaccess.thecvf.com/content/CVPR2022/html/Parger_DeltaCNN_End-to-End_CNN_Inference_of_Sparse_Frame_Differences_in_Videos_CVPR_2022_paper.html).
- Alpaydin and Kaynak, UCI Optical Recognition of Handwritten Digits: [dataset DOI](https://doi.org/10.24432/C50P49). Preserved attribution is authoritative for the imported data.
- AMD, *7 Series GTX/GTH Transceivers User Guide*, UG476: [document](https://docs.amd.com/api/khub/documents/SgVweevU5cLv0LyXoCVoPg/content). Reference clock selection, clock-loss detection, loopback and transceiver requirements.
- AMD PG054, *7 Series PCIe GTX Transceiver Ports*: [documentation](https://docs.amd.com/r/en-US/pg054-7series-pcie/GTX-Transceiver-Ports).
- OpenXC7 source revision f6504d…: [FASM writer](https://github.com/openXC7/nextpnr/blob/f6504d2913b10157c8e45eb9f6c4b5916d67ee23/himbaechel/uarch/xilinx/fasm.cc). Local hashes and patch records identify what was actually tested.
- openPCIE's openXC7 build findings: [maintainer report](https://github.com/chili-chips-ba/openPCIE/blob/main/4.build/hw_build.openXC7/README.md). Artix/GTP precedent motivated an audit; it is not evidence of a Kintex repair.
- regymm, *pcie_7x*: [project](https://github.com/regymm/pcie_7x), [bring-up issue](https://github.com/regymm/pcie_7x/issues/2). Other boards/cables and source revisions are not interchangeable golden images.
- BaseC manufacturer page: [product](https://bochenjingxin.com/enterprise/products/92fbf1de-fae9-4707-abc7-4e628b02ae84); supplied seller [HGeek board listing](https://www.hgeek.com/products/hamgeek-xc7k325t-kintex-7-base-development-board-fpga-development-board-onboard-0-96-inch-oled-1); alternate [OpenSourceSDRLab listing](https://opensourcesdrlab.com/products/fpga-xilinx-kintex-7-xc7k325t-pcie-development-board-with-dual-gigabit-ethernet-ports-dual-10-gigabit-sfp-optical-communication?VariantsId=10997). Specifications do not establish exact revision wiring or multi-supply isolation.
- MSI motherboard [specification](https://www.msi.com/Motherboard/PRO-Z790-A-MAX-WIFI/Specification).
- Microsoft [PnPUtil syntax](https://learn.microsoft.com/en-us/windows-hardware/drivers/devtest/pnputil-command-syntax) and [device reset interface](https://learn.microsoft.com/en-us/windows-hardware/drivers/kernel/working-with-guid-device-reset-interface-standard). API availability is distinct from access permission and safely targeting this slot.
- Linux [PCI sysfs interface](https://www.kernel.org/doc/html/latest/PCI/sysfs-pci.html), used by the experimental native host adapter.

## Appendix A. Handoff instructions for another AI

The following is a starting brief, not permission to bypass current session rules:

```text
Work on the FPGA project folder (<NAS>\FPGA).
Read Review/Review.md and latest CURRENT-STATUS.md, then source-bound receipts.
User goal: enhance CPU by retained-state, programmable work suppression and
prepared outputs. Do not turn the project into CPU-replacement benchmarking.

Validated core: node-context-v8/candidate11; 16 nodes, 32 BRAM banks,
128 KiB, four retained contexts, runtime graph and atomic configuration.
Broad physical acceptance exists. Older v8 README/progress text can be stale.
18x result = early sparse FPGA pipeline, not CPU speedup.
5.356x result = fixed small integer delta inference, not FPGA training.
No measured FPGA watts/joules, end-to-end CPU benefit, DDR or DMA.

Last confirmed running SRAM: V25 internal PCS PRBS diagnostic, SHA256
4999a21446dfd2661f85795e775de318f462ff4f3e23b5992da06a485156eb73.
It has NO PCIe endpoint; enumeration is not a V25 success criterion.
Current boot flash is an older approved full Gen1 x1 endpoint image;
power loss changes the volatile situation. Identify before acting.

V25 startup capture is pending in reviewed evidence. Read saved automatic
and read-*-receipt files before programming. Preserve retained history.
The last PnP rescan was denied by Windows with exit5, not completed.
Do not guess/reset a root port or restart Windows without current approval.

PCIe endpoint evidence: all four lanes detect receiver present, startup
100/125 MHz clocks run about4.6s, zero RXVALID/active, no Windows endpoint.
Real buffer/selector compiler bugs were repaired but did not fix the link.
Adjacent-quad internal PCS has passed; original lane0 local-ref PCS is next.

Keep each hypothesis isolated and report negative results. Use exact hashes,
matching packet ABI, independent expected counts, positive error injection,
all required final setup targets and rollback verification. Do not treat
return0, a PASS label, a frame hash or a submodule proof as whole-system proof.
Do not repeat identical restarts or consume tokens polling long builds;
take breaks during unavoidable waits. Preserve user changes and backups.
```

## Appendix B. JTAG diagnostic decoding essentials

Readers target exactly Digilent<serial> / xc7k325t_0, six-bit instruction register and nominal3 MHz JTAG. Existing scripts handle capture priming, settling, instruction reassertion and TAP/BYPASS cleanup. Use them rather than guessing BSCAN instructions or bit order. TAP reset is not an assertion that the FPGA's application reset occurred.

| Endpoint diagnostic chain | Instruction | Layout |
| --- | --- | --- |
| USER1 | 2 | V15-family four-lane256-bit witness; requestedGen1/x4 and per-lane qualified detection |
| USER2 | 3 | 512-bit frequency/history record, version10 |
| USER3 | 34 | 192-bit OOB record, version11 |
| USER4 | 35 | 512-bit receive-path record, version13 |

Those layouts apply to endpoint diagnostics such as V24, not V25. In V25, USER1 carries a256-bit self-test record with magic0x4d435042, version25, config1(PCS). Earlier internal tests used USER2 for a separate256-bit reference monitor with magic0x4d435043/version20; do not decode it as the endpoint frequency512 layout.

V25 fields by least-significant-bit offset:

| Offset | Width | Meaning |
| --- | --- | --- |
| 0 | 32 | Magic0x4d435042 |
| 32 | 8 | Version25 |
| 40 | 8 | Config1 / PCS loopback |
| 48 | 32 | SYS50-derived nominal milliseconds |
| 80 | 16 | Status: MMCM, CPLL, TXdone, RXdone, finished, ready, forceerror, currenterror, test-time-locklost; bits9–15 reserved |
| 96 | 32 | Clean cycles |
| 128 | 32 | Initial clean error cycles |
| 160 | 32 | Injected error cycles |
| 192 | 32 | Final clean error cycles |
| 224 | 32 | Total test cycles |

V21/V22 assign status bits9/10 to reference/feedback loss and reserve only bits11–15. Applying that decoder to V25 or the old simple layout would be incorrect. All counters here count cycles/events under the test's gating; they are not serial bit-error rates. Stable frozen payloads help readout but do not prove general asynchronous multibit CDC correctness.

## Appendix C. Scope boundaries of this review package

The manuscript synthesizes user intent and the saved evidence accessible at preparation. It does not claim to reconstruct every unrecorded chat decision, every abandoned temporary process or every electrical condition. Where raw evidence is missing or an older narrative conflicts with a later acceptance receipt, the conflict is stated and original locations retained. Raw test artifacts and source remain necessary to reproduce or challenge a result.

No original experiment has been rerun merely to create this paper. Snapshot copying and document checks validate the handoff package, not the FPGA. Publication hashes, local-link checks, numerical ratio checks and PDF text checks are described in `Validation.json`. A future AI must recheck current hardware/software state rather than treating this dated review as live telemetry.
