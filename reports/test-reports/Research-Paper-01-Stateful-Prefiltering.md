# Stateful Parallel Prefiltering Before a Cached Serial Consumer: An FPGA Evaluation

MCPU Project — Technical research draft, version 1.0 — 26 October 2026

Prepared from recorded experiments with AI assistance. Authorship and affiliations have not been assigned. Not peer reviewed. No new hardware measurements were collected while preparing this paper.

## Abstract

Repeated observations can impose downstream inspection costs even when a consumer already caches expensive calculations. We evaluate a small stateful FPGA prefilter that compares eight input lanes in parallel and publishes relevant lane changes before a cached serial worker. Bypass and filtering modes share the source, worker, arithmetic kernel, clock and result map. Across 40 normal runs forming 20 matched pairs and two deliberate result-corruption tests, the design accepted 791,810,560 synthetic scalar observations. In a representative sparse case, filtering reduced measured pipeline cycles from 18,941,946 to 1,051,088, a ratio of 18.021x, while both modes executed 8,447 useful kernel jobs and produced identical checked final results. A longer sparse pair yielded 18.060x; dense controls yielded 1.000x. The experiment demonstrates avoided downstream inspections and backpressure in a specific on-chip architecture. It does not establish CPU superiority, external-memory bandwidth improvement, energy savings, or a complete programmable MCPU framework.

## 1. Introduction

The proposed Memory Control Processing Unit (MCPU) retains observations near a computation, detects relevant changes, and organizes the resulting work. Its central objective is to reduce unnecessary processing rather than merely execute the same repeated work on a different processor. This paper investigates one narrow question: can parallel state comparisons reduce the cost of feeding a serial consumer that already avoids recomputing unchanged results?

That distinction matters for interpreting the baseline. Replacing a consumer that recomputes every repeated input would mix avoided inspection with avoided useful arithmetic. Here both modes retain the worker's own cache. Each relevant update must execute the same kernel in both modes. The front bank can therefore help only by reducing the number of values the worker inspects and by relieving backpressure.

The contribution is an artifact-backed case study: a bounded hardware implementation, a declared cycle model, independent correctness checks, and a density-dependent physical evaluation. No claim of algorithmic priority or superiority to an optimized general-purpose processor is made. Runtime-configurable graphs, external memory and general dependency invalidation remain outside this implementation.

## 2. Context and related work

Avoiding repeated work is a broader incremental-computation principle. Differential dataflow retains and processes updates within a model supporting nested iteration [R1]. That work concerns a software dataflow model rather than the particular hardware front-bank/serial-worker organization studied here. This prototype does not implement its versioned execution semantics.

Change-based inference also exploits repeated information in a different application domain. CBinfer evaluates neural-network regions affected by changes between video frames [R2]. Its existence is a reason to separate the general incremental-computation idea from this project's specific implementation and evidence. We neither reproduce its benchmarks nor compare our cycle ratios with its reported performance.

The present experiment isolates a simpler mechanism: a parallel retained-state comparison bank reduces inspections before one fixed consumer. The engineering result should be read within that scope, not as evidence that these broad ingredients are new.

## 3. Architecture and state contract

The front bank has eight 32-bit lanes and 32 retained locations per lane, for 256 scalar values (1 KiB of value state). A batch specifies one common address and eight values. A 32-bit mask selects relevant changed bits; bypass publishes all lanes. A previously unseen location is published regardless of the mask. Every accepted observation updates history, including an observation whose change is suppressed.

A lane-valid bitmap identifies publications; a ready/valid output slot preserves valid payload while the consumer is blocked. Reset invalidates retained state and intentionally discards pending output. The reference is the immediately previous accepted observation, not the last value reported to a CPU. In particular, changing a mask does not replay previously hidden fields; the caller must explicitly reset when a new interpretation requires republication.

![Shared source, comparison bank and cached worker.](figures/pipeline-architecture.svg)

Figure 1. Both measurement modes use the same implemented pipeline. Selecting front-bank bypass preserves the worker cache and arithmetic behavior. UART is a control/report interface, not the timed input source.

The worker inspects selected values serially. Its own value/validity cache decides whether to run a configured 1..16-round kernel. For a relevant cell update, initialize h = value XOR cell_index XOR 0xD1B54A35. Each round computes rotate_left(h, 5) + (h XOR 0xA5A5A5A5), modulo 2^32. This is a real sequential arithmetic workload, but it is intentionally a toy kernel rather than an instruction-accurate CPU or application benchmark.

## 4. Experimental method

### 4.1 Workload generation

Input batches are generated on chip. For batch index n, address a = n mod 32 and visit v = floor(n/32). For lane l, epoch = (v + 13l + 7a) >> s, where s is the configured change shift. The input value is epoch XOR seed XOR (((l+1) * 0x9E3779B9) mod 2^32) XOR (a * 0x01010101). Offsets stagger changes across lanes and addresses. An input remains stable while backpressured.

The campaign covers batch exponents 5..24 at selected settings, change shifts 0, 1, 4, 10 and 24, kernel rounds 1, 8 and 16, several seeds and an initially zero-valued cell. These are synthetic controlled traces, not measurements of sensors, SRAM, DDR3 or disks.

### 4.2 Comparator and measurement boundary

The cached baseline passes every lane through the front bank. The filtered mode publishes only relevant lanes. Both share the complete fabric, so this is a mode comparison rather than a comparison of separately area-minimized designs.

The hardware cycle counter starts in RUN and stops after the final accepted batch, an empty front output slot and an idle worker. It includes source stalls and drain. Configuration reception, reset/preparation, final checking and UART reports are excluded. At the nominal 50 MHz oscillator, cycles can be converted to time; the oscillator was not independently calibrated. The within-clock cycle ratio does not depend on that conversion.

### 4.3 Independent verification

After drain, a checker independently derives each final expected input from the source formula, recomputes its kernel result and visits all 256 result cells. The oracle does not reuse the worker's observation cache. Rust independently calculates the final fingerprint, useful jobs, publications, inspections and exact expected cycles. Completed summaries are queried again to verify stability.

For N batches, R rounds and J useful updates, baseline cycles are 2 + 18N + RJ. A filtered batch containing k changed lanes needs (2+R)k+2 worker service cycles; the predictor also accounts for the one-entry front output buffer and backpressure. Its recurrence was checked against a separate literal cycle scheduler on 440 small configurations.

Eleven UART-driven RTL fixtures and the recorded 14-test Rust suite pass. The actual eight-lane comparison-bank RTL, including its timing optimization, passes fresh base cases, temporal induction and five reachability covers. That proof concerns bank invariants, not the entire controller, worker, toolchain or silicon. Two physical fault modes flip bit 0 of result cell 0; each must report exactly one bad cell and the expected diagnostics.

## 5. Results

### 5.1 Main density sweep

All 40 normal runs match expected counters and final fingerprints with zero checker errors. The two deliberate fault runs each report one expected bad cell. Across the 42 runs, the checker performs 10,752 final cell visits and the counters total 1,861,424,563 timed cycles. A subsequent clean sparse restoration passes and is excluded from these totals.

The following pairs use 8,388,608 scalar inputs and eight kernel rounds:

| Change pattern | Baseline cycles | Filtered cycles | Cycle ratio | Useful jobs, both modes |
| --- | --- | --- | --- | --- |
| Dense | 85,983,234 | 85,983,234 | 1.000000x | 8,388,608 |
| Approximately half | 52,429,826 | 44,041,474 | 1.190465x | 4,194,432 |
| Approximately 1/16 | 23,070,594 | 6,293,890 | 3.665554x | 524,528 |
| Approximately 1/1024 | 18,941,946 | 1,051,088 | 18.021275x | 8,447 |
| Unchanged after initialization | 18,876,418 | 1,051,088 | 17.958932x | 256 |

![Measured cycle ratios by change density.](figures/pipeline-cycle-ratios.svg)

Figure 2. Physical cycle ratios for the five main density cases. The dashed line denotes equal execution time. These are deterministic per-configuration observations, not statistical confidence intervals or CPU comparisons.

In the approximately 1/1024 case, inspections decline from 8,388,608 to 8,447, while useful kernel jobs remain 8,447 in both modes. Nominal compute time is 378.839 ms versus 21.022 ms. The central result is therefore the avoidance of redundant inspections, not fewer required kernel evaluations.

### 5.2 Longer controls and configuration coverage

A 134,217,728-value sparse pair takes 303,040,506 versus 16,779,728 cycles (18.059918x), with 131,327 useful jobs in both modes. The long unchanged case reduces inspections from 134,217,728 to 256, but improves pipeline time by about 17.997x. The much larger inspection reduction is not a corresponding whole-system work or energy reduction: the front end still receives and compares every value.

A dense control of 33,554,432 values takes 343,932,930 cycles in both modes. This supplies an important no-benefit case. Appendix A lists every normal matched pair rather than presenting only favorable settings.

## 6. Discussion and threats to validity

The roughly 18x result depends on the selected serial worker. In sparse operation the source/filter front end approaches one eight-value batch per clock, while bypass forces repeated word inspections. A CPU with a different data layout, vectorized comparison, maintained dirty lists or direct event inputs may remove some of the same costs. No such CPU comparison was measured in this campaign.

All retained state is small and on chip. Scaling state requires evaluating memory ports, locality, routing, queue capacity and external transfers, not just adding comparators. This experiment does not test the hypothesis that GPIO count becomes the primary limiter. It also does not test automatic state invalidation for changing programs, timers or cross-input dependencies.

Formal evidence supports the specified bank semantics; simulation, host models and final-state physical checks support the integrated workload. Final-state checking does not by itself observe every transient internal result. Hashes and independent counters strengthen artifact identity and consistency but are not a proof of the whole physical system. The campaign is finite, not lifetime or electrical-corner qualification.

The design expends extra parallel comparison/storage resources. Area-minimized alternatives and power were not measured. Hence cycle savings must not be translated into energy savings. Initial console JSON omitted seeds, although the host validated decoded seeds before printing; the preserved case manifest records them. The paired data were reconciled against that manifest.

## 7. Reproducibility and implementation history

The board is a Kintex-7 Base C-FMC with detected device XC7K325T. Vendor package/speed information identifies a -2 part; the available open database uses -1 timing. Tests use a nominal 50 MHz clock. OpenXC7/Yosys implement the design; Vivado performs JTAG volatile programming. Startup flash was not written.

An initial route estimated only 43.69 MHz and was not loaded. A comparison-controlled wide payload-register enable was removed from the critical path: payload/address capture occurs on acceptance while publication is controlled separately by valid. Invalid payload is unspecified; valid latency and stalled stability remain unchanged. Fresh formal checks pass, and the final router estimate is 52.82 MHz. The build now gates assembly on routing JSON because a successful router exit alone can conceal a timing failure.

The tested bitstream SHA256 is `19a1f4d631947c272b2ae38289f8483cf2d4d3533dab2dd4960a2baf7fb427d6`. Local build paths, source hashes, raw reports, cases and executable are preserved in the artifact references below. Recorded onchip-v3 commands use COM5 with --onchip; those commands must not be used against the newer classifier image without loading the matching design. Reproduction would deliberately change test state and is not performed by preparing this paper.

## 8. Conclusion

Parallel retained-state prefiltering reduced measured cycles in a declared synthetic FPGA pipeline even when the serial consumer already cached useful computations. Sparse matched cases yielded approximately 18x fewer pipeline cycles, with identical useful-job counts and checked final results; dense controls yielded no benefit. This supports a focused MCPU mechanism: moving repeated relevance checks into a parallel stateful front end can spare downstream inspections. Demonstrating practical application acceleration still requires representative workloads, efficient competing implementations and realistic input/output costs.

## References and artifact availability

[R1] F. McSherry, D. G. Murray, R. Isaacs and M. Isard. Differential dataflow. CIDR, 2013. [Primary paper](https://www.cidrdb.org/cidr2013/Papers/CIDR13_Paper111.pdf).

[R2] L. Cavigelli, P. Degen and L. Benini. CBinfer: Change-Based Inference for Convolutional Neural Networks on Video Data. 2017. [Primary manuscript](https://arxiv.org/abs/1704.04313).

[A1] [Physical run records](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/artifacts/hardware-results.json); [all paired comparisons](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/artifacts/paired-results.json); [case manifest](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/artifacts/cases.jsonl).

[A2] [Raw physical log](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/logs/hardware-onchip.log); [clean restoration](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/logs/hardware-final-clean.log); [RTL simulation](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/logs/simulation.log).

[A3] [Methods and reproduction record](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/README.md); [bank proof](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/formal/induction.log); [passing timing](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/artifacts/routing.json); [failed initial timing](../backups/mcpu-before-ml-2026-10-26-191846Z/mcpu/onchip-v3/logs/first-route-failed.json).

Original-code distribution licensing remains undecided. Literature is cited for context; no cited implementation was imported for this experiment. Primary-source references were checked during preparation on 26 October 2026.

## Appendix A. All normal matched pairs

The seed is hexadecimal. Mode pairs are not independent statistical repetitions. The two deliberate fault runs are excluded from this normal-pair table but remain in A1.

| log2 batches | Change shift | Rounds | Seed | Baseline cycles | Filtered cycles | Ratio |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | 0 | 1 | 1234abcd | 834 | 834 | 1.000000x |
| 8 | 4 | 1 | 1234abcd | 4978 | 1394 | 3.571019x |
| 12 | 24 | 8 | 1234abcd | 75778 | 6608 | 11.467615x |
| 20 | 0 | 1 | 1234abcd | 27262978 | 27262978 | 1.000000x |
| 20 | 1 | 1 | 1234abcd | 23068802 | 14680450 | 1.571396x |
| 20 | 4 | 1 | 1234abcd | 19398898 | 2622194 | 7.397964x |
| 20 | 10 | 1 | 1234abcd | 18882817 | 1049352 | 17.994741x |
| 20 | 24 | 1 | 1234abcd | 18874626 | 1049352 | 17.986935x |
| 20 | 0 | 8 | 1234abcd | 85983234 | 85983234 | 1.000000x |
| 20 | 1 | 8 | 1234abcd | 52429826 | 44041474 | 1.190465x |
| 20 | 4 | 8 | 1234abcd | 23070594 | 6293890 | 3.665554x |
| 20 | 10 | 8 | 1234abcd | 18941946 | 1051088 | 18.021275x |
| 20 | 24 | 8 | 1234abcd | 18876418 | 1051088 | 17.958932x |
| 24 | 10 | 8 | 1234abcd | 303040506 | 16779728 | 18.059918x |
| 24 | 24 | 8 | 1234abcd | 301991938 | 16779728 | 17.997427x |
| 22 | 0 | 8 | 1234abcd | 343932930 | 343932930 | 1.000000x |
| 16 | 0 | 16 | 1234abcd | 9568258 | 9568258 | 1.000000x |
| 20 | 10 | 16 | 1234abcd | 19009522 | 1057328 | 17.978832x |
| 16 | 4 | 8 | 9e3779b9 | 1443714 | 395650 | 3.648968x |
| 16 | 4 | 8 | ffffffff | 1443714 | 395650 | 3.648968x |
