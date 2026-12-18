"""Research-draft document worker. Uses saved results only; no hardware access."""
from pathlib import Path
import json,re,html
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
BASE=Path(__file__).resolve().parent;OUT=BASE/'output'
backup=(BASE/'input/backup.txt').read_text(encoding='utf-8-sig').strip()
OLD='../backups/'+backup+'/mcpu/onchip-v3/'
ML='../incremental-ml-v1/'
def load(n):return json.loads((BASE/'input'/n).read_text(encoding='utf-8-sig'))
pairs=load('pairs.json');runs=load('onchip.json');ml=load('ml.json')
assert len(pairs)==20 and len(runs)==42 and len(ml['runs'])==30
assert sum(r['input_values'] for r in runs)==791810560
for p in pairs:assert abs(p['baseline_cycles']/p['filtered_cycles']-p['cycle_ratio'])<1e-10
plt.rcParams.update({'font.size':10,'svg.fonttype':'none','axes.spines.top':False,'axes.spines.right':False})
selected=[next(p for p in pairs if p['log_batches']==20 and p['kernel_rounds']==8 and p['change_shift']==s) for s in (0,1,4,10,24)]
fig,ax=plt.subplots(figsize=(7.3,3.0),layout='constrained')
values=[p['cycle_ratio'] for p in selected]
ax.bar(range(5),values,color=['#7b8794','#416f9d','#416f9d','#155b83','#155b83'])
ax.axhline(1,color='#333333',lw=.8,ls='--');ax.set_ylim(0,20.5)
ax.set_xticks(range(5),['Dense','About 1/2','About 1/16','About 1/1024','After initial\npublication'])
ax.set_ylabel('Baseline cycles / filtered cycles')
for i,v in enumerate(values):ax.text(i,v+.3,f'{v:.3f}x',ha='center')
fig.savefig(OUT/'figures/pipeline-cycle-ratios.svg');plt.close(fig)
fig,ax=plt.subplots(figsize=(7.3,1.9),layout='constrained');ax.set_xlim(0,10);ax.set_ylim(0,2);ax.axis('off')
for x,w,text in [(0.05,2.2,'Synthetic source\n8 values per batch'),(3,2.7,'Stateful front bank\nfilter or bypass'),(6.5,3.3,'Same cached serial worker\ninspect -> optional kernel')]:
    ax.add_patch(FancyBboxPatch((x,.7),w,.9,boxstyle='round,pad=0.04',facecolor='#eaf1f7',edgecolor='#48647e'))
    ax.text(x+w/2,1.15,text,ha='center',va='center',fontsize=9)
ax.annotate('',xy=(2.95,1.15),xytext=(2.3,1.15),arrowprops={'arrowstyle':'->'})
ax.annotate('',xy=(6.45,1.15),xytext=(5.75,1.15),arrowprops={'arrowstyle':'->'})
ax.text(5,.22,'Timed: source stalls + bank + worker + drain. Final checking and UART excluded.',ha='center',fontsize=8)
fig.savefig(OUT/'figures/pipeline-architecture.svg');plt.close(fig)
fig,ax=plt.subplots(figsize=(7.3,3.0),layout='constrained')
values=[r['cycle_speedup'] for r in ml['scenarios']]
ax.bar(range(5),values,color=['#a34c43','#7b8794','#155b83','#416f9d','#a34c43'])
ax.axhline(1,color='#333333',lw=.8,ls='--');ax.set_ylim(0,6.15)
ax.set_xticks(range(5),['Unrelated\ndigits','Identical\nrepeats','One pixel\nchanges','Progressive\ndrawing','Extreme\ntransitions'])
ax.set_ylabel('Ordinary cycles / incremental cycles')
for i,v in enumerate(values):ax.text(i,v+.1,f'{v:.3f}x',ha='center')
fig.savefig(OUT/'figures/classifier-cycle-ratios.svg');plt.close(fig)
r=ml['scenarios'][2]
fig,ax=plt.subplots(figsize=(7.3,2.8),layout='constrained')
ax.bar([-.18,.82],[r['ordinary_mac1'],r['ordinary_mac2']],width=.36,label='Ordinary',color='#7b8794')
ax.bar([.18,1.18],[r['incremental_mac1'],r['incremental_mac2']],width=.36,label='Incremental',color='#155b83')
ax.set_xticks([0,1],['Input -> hidden','Hidden -> output']);ax.set_ylabel('Executed MAC operations');ax.legend(frameon=False)
fig.savefig(OUT/'figures/classifier-mac-counts.svg');plt.close(fig)
def table(head,rows):return '\n'.join(['| '+' | '.join(head)+' |','| '+' | '.join(['---']*len(head))+' |']+['| '+' | '.join(map(str,r))+' |' for r in rows])
main_table=table(['Change pattern','Baseline cycles','Filtered cycles','Cycle ratio','Useful jobs, both modes'],[[name,f"{p['baseline_cycles']:,}",f"{p['filtered_cycles']:,}",f"{p['cycle_ratio']:.6f}x",f"{p['useful_kernel_jobs_each']:,}"] for name,p in zip(['Dense','Approximately half','Approximately 1/16','Approximately 1/1024','Unchanged after initialization'],selected)])
appendix=table(['log2 batches','Change shift','Rounds','Seed','Baseline cycles','Filtered cycles','Ratio'],[[p['log_batches'],p['change_shift'],p['kernel_rounds'],f"{p['seed']:08x}",p['baseline_cycles'],p['filtered_cycles'],f"{p['cycle_ratio']:.6f}x"] for p in pairs])
paper1='''# Stateful Parallel Prefiltering Before a Cached Serial Consumer: An FPGA Evaluation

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

{{MAIN_TABLE}}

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

[A1] [Physical run records]({{OLD}}artifacts/hardware-results.json); [all paired comparisons]({{OLD}}artifacts/paired-results.json); [case manifest]({{OLD}}artifacts/cases.jsonl).

[A2] [Raw physical log]({{OLD}}logs/hardware-onchip.log); [clean restoration]({{OLD}}logs/hardware-final-clean.log); [RTL simulation]({{OLD}}logs/simulation.log).

[A3] [Methods and reproduction record]({{OLD}}README.md); [bank proof]({{OLD}}formal/induction.log); [passing timing]({{OLD}}artifacts/routing.json); [failed initial timing]({{OLD}}logs/first-route-failed.json).

Original-code distribution licensing remains undecided. Literature is cited for context; no cited implementation was imported for this experiment. Primary-source references were checked during preparation on 26 October 2026.

## Appendix A. All normal matched pairs

The seed is hexadecimal. Mode pairs are not independent statistical repetitions. The two deliberate fault runs are excluded from this normal-pair table but remain in A1.

{{APPENDIX}}
'''
paper1=paper1.replace('{{MAIN_TABLE}}',main_table).replace('{{APPENDIX}}',appendix).replace('{{OLD}}',OLD)
(OUT/'Research-Paper-01-Stateful-Prefiltering.md').write_text(paper1)
ml_table=table(['Sequence','Frames/run','Ordinary cycles','Incremental cycles','Cycle ratio'],[[r['name'],r['frames'],f"{r['ordinary_cycles']:,}",f"{r['incremental_cycles']:,}",f"{r['cycle_speedup']:.6f}x"] for r in ml['scenarios']])
mac_table=table(['Layer','Ordinary MACs','Incremental MACs','Operation-count ratio'],[['Input to hidden',414560,9120,f'{414560/9120:.3f}x'],['Hidden to output',61050,52440,f'{61050/52440:.3f}x'],['Total',475610,61560,f'{475610/61560:.3f}x']])
paper2='''# Exact Stateful Delta Inference for a Quantized Neural Classifier on Kintex-7

MCPU Project — Technical research draft, version 1.0 — 26 October 2026

Prepared from recorded experiments with AI assistance. Authorship and affiliations have not been assigned. Not peer reviewed. No new hardware measurements were collected while preparing this paper.

## Abstract

Temporal input sparsity can reduce neural inference work if retained state is updated without introducing numerical inconsistency. We implement a trained 64-input, 32-hidden-unit, 10-output integer classifier on a Kintex-7 FPGA and compare full recomputation with exact delta inference on the same serialized arithmetic datapath. The incremental mode retains unrounded preactivation sums, applies changed-pixel contributions, recomputes quantized hidden activations and propagates their exact differences. Independent Rust and NumPy references, complete RTL replay and per-frame on-chip teacher checks support numerical agreement. Thirty physical runs cover 16,230 frame inferences with zero reported state mismatches. On a synthetic single-pixel-change sequence, cycles decline from 1,028,276 to 191,984 (5.356x); progressive drawings yield 2.020x. Unrelated digits and extreme transitions are slower incrementally. The integer model classifies 1,722 of 1,797 unique held-out digits correctly (95.83%). Results establish a small, fixed-model feasibility case, not large-model training acceleration or superiority to a PC/GPU.

## 1. Introduction

An unchanged input does not automatically imply an unchanged computation: other inputs, model parameters, timing and interpretation can invalidate results. Within a fixed neural model, however, its dependency equations can be made explicit. This provides a tractable application for the MCPU objective of retaining state and organizing updates so that downstream processing performs less unnecessary work.

A fully connected layer is particularly instructive. One changed pixel affects many hidden neurons, so spatial sparsity does not remain sparse automatically. Furthermore, nonlinear activation and integer rounding prevent naively pushing input differences through a whole network. A working implementation must preserve exact preactivation state and evaluate the nonlinear boundary at the correct point.

This paper evaluates that mechanism on a trained small classifier. Both modes use one shared serialized neural MAC datapath. The ordinary mode already skips zero-valued operands and reuses identical-frame results. This avoids attributing obvious caching gains exclusively to the incremental mode. The study reports every input pattern, including cases where delta updates cost more than recomputation.

## 2. Related work and positioning

CBinfer exploits changes between video frames to avoid some repeated convolutional-network processing [R1]. DeltaCNN develops sparse feature-update propagation for practical video CNN inference, addressing the difficulty of turning arithmetic sparsity into hardware execution savings [R2]. These are directly relevant precedents for change-driven inference. Their networks, numerical policies, platforms and baselines differ from the present integer multilayer perceptron, so their performance numbers are not compared with ours.

Our experiment is a small exact-integer FPGA case study with retained preactivation sums, a controlled shared-datapath comparison and extensive internal-state checks. It does not establish the novelty of incremental neural inference, reproduce either prior framework, implement a general CNN accelerator, or demonstrate a broadly programmable memory-control mesh. No code from those frameworks was imported.

## 3. Model, data and numerical contract

### 3.1 Training and held-out evaluation

The UCI Optical Recognition of Handwritten Digits dataset [R3] supplies 64 integer features per example, each in 0..16, and labels 0..9. We retain its official split: 3,823 training examples from 30 writers and 1,797 test examples from 13 different writers. The network has one 32-unit ReLU hidden layer and ten outputs.

Offline CPU training uses scikit-learn MLPClassifier with seed 1729, input scaling x/16, learning rate 0.003, alpha 0.001, maximum 600 iterations and early stopping with a 15% validation fraction and patience 30. The recorded run stops after 141 iterations. Weights and activation scaling are determined using training data only; held-out examples do not calibrate quantization. Observed tools are Python 3.14.4, NumPy 2.5.4 and scikit-learn 1.9.1. Training does not run on the FPGA.

### 3.2 Quantization

For each floating weight matrix Wf, choose a power-of-two scale K = 2^floor(log2(127/max(abs(Wf)))) and round K*Wf to signed 8-bit integers. First-layer bias is round(b1f * 16K1). A shift S is calibrated from training-set preactivations to scale positive hidden outputs into eight bits; the observed S is 5. Output bias is round(b2f * 16K1K2/2^S).

The deployed integer model is defined by the following equations. Indices i, j and k address 64 inputs, 32 hidden units and ten classes, respectively:

    A_j(t) = B1_j + sum_i W1_ij * X_i(t)
    H_j(t) = min(255, floor(max(A_j(t), 0) / 2^5))
    Y_k(t) = B2_k + sum_j W2_jk * H_j(t)
    prediction(t) = lowest index attaining max_k Y_k(t)

Accumulators, biases and output scores are signed 32-bit. Hidden activations are unsigned eight-bit. Maximum absolute bounds derived from absolute weights, bias and all allowed input values are 30,053 for layer 1 and 320,224 for layer 2. These bound the allowed hybrid intermediate vectors as values are updated sequentially, so the retained-state arithmetic does not rely on overflow cancellation.

The integer model obtains 1,722/1,797 correct test predictions (95.83%); the floating model obtains 1,724/1,797 (95.94%). This is two fewer correct predictions overall. Exact agreement in this paper means agreement with the integer model, not identity with floating inference.

## 4. Incremental algorithm and exactness

After a completed frame, retain X(t-1), raw sums A(t-1), quantized hidden values H(t-1) and scores Y(t-1). Define pixel difference dX_i = X_i(t) - X_i(t-1). Update only nonzero differences:

    A_j(t) = A_j(t-1) + sum_i W1_ij * dX_i

After all pixel contributions are applied, evaluate the activation function Q at the updated raw sums. Define dH_j = Q(A_j(t)) - H_j(t-1), then update:

    Y_k(t) = Y_k(t-1) + sum_j W2_jk * dH_j

By linearity of the two affine layers, these equations equal full integer recomputation if the previous-state invariant holds. The nonlinear step is recomputed from the complete updated raw sum; it is not approximated by applying Q to input deltas. Quantization and clipping therefore occur at the same boundary as in ordinary inference.

First-frame initialization requires care. Raw sums start at B1 and scores at B2, but bias-induced hidden activations must still be evaluated, including for an all-zero input. The implementation establishes the completed-frame invariant on the first frame before using identical-frame caching. A dedicated unit test covers this case. Any subsequent weight, bias, scaling or interpretation change would require invalidating/reinitializing these caches; runtime model changes are not implemented here.

One shared signed MAC path handles pixel values or signed pixel deltas for layer 1 and hidden values or signed hidden deltas for layer 2. ROM reads and the same control/datapath serve both modes. Ordinary inference clears accumulators to bias for changed frames, skips zero pixel/hidden operands, and returns cached results for identical frames. Incremental inference skips zero deltas and also caches identical frames. The comparison is therefore between two update policies on one declared hardware organization, not two independently optimized accelerators.

## 5. Experimental method

### 5.1 Sequences

Five sequences total 2,705 frames. The first is the official 1,797-example held-out set in file order. The second repeats the first held-out image 128 times. The third starts from another image and performs 255 deterministic single-pixel modifications, producing 256 frames. The fourth reveals each of eight images from a blank frame, one pixel at a time: 8 x 65 = 520 frames. The fifth is four extreme frames: all zero, all 16, all zero, all 16.

The perturbation and partial-drawing frames are synthetic temporal controls, not natural video. They are assigned an unscored label rather than an asserted digit identity. Recognition accuracy is evaluated only on real, unmodified digit images; repeated images are not independent accuracy samples.

### 5.2 Verification and physical protocol

NumPy exports integer weights, sequences and teacher states. An independent Rust implementation verifies every first-layer sum, hidden activation, output score and predicted class for both modes on all frames. Five recorded Rust unit tests cover transitions/clipping/negative deltas/cache behavior, zero input with nonzero bias, class ties, 4,096 dense transitions and CRC. Formatting and strict Clippy pass; Windows is the validated host runtime.

Complete RTL replay covers every sequence and both modes. A wire-level UART simulation checks pixel-change summaries and CRC. Separate simulated mutations corrupt a teacher sum, a weight attached to a nonzero input and a teacher class. Each corruption produces one detected mismatch; restored clean ordinary/incremental runs have zero errors. These are simulation faults, not physical bit-flip tests.

The FPGA stores inputs, weights and teacher ROMs. After each inference it checks all 32 raw sums, 32 hidden values, ten scores and the class; verification cycles are outside the measured compute counter. Thirty physical runs comprise five sequences, two modes and three repetitions, with middle-repetition order reversed. The host checks every summary field against the simulation/reference, validates CRC and command/sequence metadata, rereads stable snapshots and checks that an unknown command changes nothing.

### 5.3 Timing boundary

The hardware counter includes image fetch/change detection, ordinary per-changed-frame accumulator initialization, weight/MAC execution, hidden quantization and argmax. It excludes scenario preparation, final teacher checks and UART traffic. UART carries no input frames during inference. The host waits 500 ms before querying, beyond the longest expected approximately 119 ms run including teacher checking. Computation time is measured by FPGA counters, not that host wait.

The target is 50 MHz; the nominal oscillator is not independently calibrated. At that frequency, time conversions follow directly from cycles. This scope is internal inference, not input acquisition, total application wall time or energy.

## 6. Physical results

All 30 runs pass, totaling 16,230 frame inferences. Internal checks report zero state mismatches. Mode pairs have equal final fingerprints, and every cycle/MAC/cache/accuracy count agrees with checked simulation. All repetitions produce identical counts for a given configuration. These are deterministic repeatability observations, not confidence intervals over independent temporal datasets.

{{ML_TABLE}}

![Cycle ratios for every sequence.](figures/classifier-cycle-ratios.svg)

Figure 1. Physical ordinary/incremental cycle ratios. Values below the dashed equality line mean incremental execution is slower. All measured scenarios are shown, including unfavorable controls.

### 6.1 Sparse pixel changes

The single-pixel sequence takes 1,028,276 ordinary cycles versus 191,984 incremental cycles, a 5.356051x ratio. At nominal 50 MHz this is 20.566 ms versus 3.840 ms of internal compute. The operation counts explain why input sparsity does not translate directly into equally large network-wide savings:

{{MAC_TABLE}}

![MAC counts in the single-pixel sequence.](figures/classifier-mac-counts.svg)

Figure 2. Layer-1 work declines sharply, but one input change often affects many hidden units, leaving substantially more output-layer work. Operation-count ratios are not cycle speedups.

### 6.2 Drawing, identical frames and unfavorable controls

Progressive drawing yields 495,444 versus 245,224 cycles (2.020373x). Both modes record 258 identical-frame cache hits because some reveals leave a zero pixel unchanged. No intermediate classification-accuracy claim is made for these partial images.

Identical-image repetition is essentially a tie: 20,654 versus 20,622 cycles. Both modes have 127 cache hits; the 32-cycle difference is one initial ordinary accumulator setup, not sustained incremental superiority.

Unrelated held-out digits take 5,178,301 versus 5,810,357 cycles: incremental execution is about 12.2% slower. Extreme transitions take 11,116 versus 15,264 cycles, about 37.3% slower incrementally. Changing a nonzero value back to zero requires a delta subtraction, while ordinary recomputation can skip a zero operand. These controls show that change-driven inference is not universally faster.

## 7. Discussion and limitations

The mechanism achieves exact temporal reuse for a known dependency graph. Its savings depend on differences, not merely the sparsity of current activations. A fully connected first layer spreads one changed input into many hidden sums; quantization may suppress some activation differences, but output sparsity is workload-dependent. Maintaining raw sums avoids numerical drift relative to the specified integer model, while preserving all changes rather than truncating small ones.

The favorable sequences were constructed to expose sparse updates. They do not establish performance on natural video, camera motion, sensor noise or SLAM. One small model, one training seed and one writer-held-out split limit generality. Repeated runs establish reproducibility of counters, not a broader distribution of input temporal statistics.

Teacher ROMs and internal checks provide strong practical evidence but are not a formal proof of the full neural engine, synthesis or physical silicon. Their independence is strengthened by separate Rust arithmetic and simulated fault detection. There is no CPU/GPU timing baseline in this experiment, no power measurement and no end-to-end transfer benchmark. Earlier UART streaming showed that communication can overwhelm compute savings; removing UART from the timing boundary isolates feasibility rather than solves deployment.

The design uses a deliberately small serialized datapath; it does not approach the FPGA's full arithmetic capacity. Most embedded memory stores test data and reference states. Synthesis reports 4,411 cells, two DSP48E1 blocks (shared neural MAC and address arithmetic), 193 RAMB18E1 and 50 RAMB36E1. These numbers describe the verified test instrument, not a minimized production accelerator. Runtime model loading, larger networks, multiple independent lanes and external memory remain future work.

## 8. Reproducibility

The tested bitstream SHA256 is `bae6c423cb7edb3eed4ccdeeeea22c3da1ce4dafe63449a75039703011045f35`. Routing estimates 94.89 MHz and passes the 50 MHz constraint; physical tests run at 50 MHz only. OpenXC7/Yosys produce the image, bitread parses it and Vivado reports startup HIGH after volatile programming. No flash writes, external DDR3 initialization or PCIe are involved.

The UCI dataset archive SHA256 is `0d7b054fea010270e9b3f06411c654c5e59547732ad626381980baffe0a23fb0`. Per-file hashes, generated weights, frames, reference states and exact exporter are retained. Library/platform changes may alter retraining despite a fixed seed, so preserved model files identify this result more precisely than a training recipe alone.

The artifact host supports offline MODEL_DIRECTORY verification and a --hardware COM5 campaign for the matching image. Hardware commands deliberately change test state. Source, logs, timing and machine-readable summaries are linked below. Preparing this paper did not retrain, rebuild or reprogram the design.

## 9. Conclusion

A fixed quantized classifier can maintain exact inference results by retaining raw sums and propagating changes across explicitly recomputed nonlinear boundaries. On this FPGA implementation, sparse single-pixel updates yield 5.356x fewer internal compute cycles and progressive drawings yield 2.020x, while dense/unrelated controls lose. This supports the MCPU objective of state-directed work reduction in one concrete computation. A practical accelerator claim still requires representative streams, efficient competing software, runtime state-management semantics and realistic data delivery.

## References and artifact availability

[R1] L. Cavigelli, P. Degen and L. Benini. CBinfer: Change-Based Inference for Convolutional Neural Networks on Video Data. 2017. [Primary manuscript](https://arxiv.org/abs/1704.04313).

[R2] M. Parger, C. Tang, C. D. Twigg, C. Keskin, R. Wang and M. Steinberger. DeltaCNN: End-to-End CNN Inference of Sparse Frame Differences in Videos. CVPR, 2022, pp. 12497-12506. [Primary paper](https://openaccess.thecvf.com/content/CVPR2022/html/Parger_DeltaCNN_End-to-End_CNN_Inference_of_Sparse_Frame_Differences_in_Videos_CVPR_2022_paper.html).

[R3] E. Alpaydin and C. Kaynak. Optical Recognition of Handwritten Digits [Dataset]. UCI Machine Learning Repository, 1998. [DOI](https://doi.org/10.24432/C50P49). Dataset license: CC BY 4.0. [Preserved attribution]({{ML}}data/ATTRIBUTION.md). The dataset authors do not endorse this project.

[A1] [Physical summary, including all 30 runs]({{ML}}artifacts/physical-summary.json); [raw physical packets]({{ML}}logs/physical-tests.log); [verification record]({{ML}}artifacts/VERIFIED.json).

[A2] [Training metrics]({{ML}}model/training-metrics.json); [training/export source]({{ML}}tools/train_export.py); [integer model]({{ML}}model/model.json); [scenario descriptors]({{ML}}model/scenarios.json).

[A3] [Rust reference log]({{ML}}logs/rust-reference.log); [unit tests]({{ML}}logs/rust-tests.log); [RTL replay]({{ML}}logs/simulation.log); [UART simulation]({{ML}}logs/transport-simulation.log); [fault tests]({{ML}}logs/fault-simulation.log).

[A4] [Engine RTL]({{ML}}rtl/ml_engine.v); [complete method and protocol]({{ML}}README.md); [routing report]({{ML}}artifacts/routing.json); [programming log]({{ML}}logs/program.log).

Original-code distribution licensing remains undecided. Primary literature was checked during preparation on 26 October 2026. External published speedups are not treated as directly comparable measurements.
'''
paper2=paper2.replace('{{ML_TABLE}}',ml_table).replace('{{MAC_TABLE}}',mac_table).replace('{{ML}}',ML)
(OUT/'Research-Paper-02-Exact-Delta-Inference.md').write_text(paper2)
def inline(s):
    s=html.escape(s)
    s=re.sub(r'!\[([^\]]*)\]\(([^)]+)\)',lambda m:'<figure><img src="'+m[2]+'" alt="'+m[1]+'"></figure>',s)
    s=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',lambda m:'<a href="'+m[2]+'">'+m[1]+'</a>',s)
    s=re.sub(r'\*\*(.*?)\*\*',r'<strong>\1</strong>',s)
    return re.sub(r'`([^`]+)`',r'<code>\1</code>',s)
def render(text):
    lines=text.splitlines();out=[];i=0
    while i<len(lines):
        s=lines[i]
        if not s.strip():i+=1;continue
        if s.startswith('#'):
            n=len(s)-len(s.lstrip('#'));out.append(f'<h{n}>'+inline(s[n:].strip())+f'</h{n}>');i+=1
        elif s.startswith('!['):out.append(inline(s));i+=1
        elif s.startswith('    '):
            code=[]
            while i<len(lines) and lines[i].startswith('    '):code.append(lines[i][4:]);i+=1
            out.append('<pre>'+html.escape('\n'.join(code))+'</pre>')
        elif s.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].startswith('|'):
                row=[v.strip() for v in lines[i].strip('|').split('|')]
                if not all(re.fullmatch('[-: ]+',v) for v in row):rows.append(row)
                i+=1
            out.append('<table><thead><tr>'+''.join('<th>'+inline(v)+'</th>' for v in rows[0])+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+inline(v)+'</td>' for v in row)+'</tr>' for row in rows[1:])+'</tbody></table>')
        else:
            p=[]
            while i<len(lines) and lines[i].strip() and not lines[i].startswith(('#','|','    ','![')):p.append(lines[i]);i+=1
            out.append('<p>'+inline(' '.join(p))+'</p>')
    return '\n'.join(out)
css='''body{font:16px/1.55 Georgia,serif;max-width:850px;margin:45px auto;padding:0 28px;color:#1c2430}h1{font-size:28px;line-height:1.22;text-align:center;margin-bottom:28px}h2{font-size:21px;margin:26px 0 10px}h3{font-size:17px;margin:18px 0 7px}p{text-align:justify;margin:10px 0}table{border-collapse:collapse;width:100%;font:12px/1.35 Arial,sans-serif;margin:16px 0}th,td{border-bottom:1px solid #a9b5c2;padding:6px;text-align:left}th{border-top:2px solid #425466;background:#f2f5f8}a{color:#174e7e;overflow-wrap:anywhere}figure{margin:18px 0}img{width:100%;max-height:280px;object-fit:contain}pre,code{font:12px/1.4 Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere}pre{padding:10px;background:#f4f6f8}figure+p{font-size:13px;color:#3c4651} @media print{@page{size:A4;margin:17mm 18mm;@bottom-center{content:counter(page);font:9pt Georgia,serif}}body{font-size:10.5pt;line-height:1.4;margin:0;padding:0;max-width:none}h1{font-size:19pt}h2{font-size:13pt;break-after:avoid}h3{font-size:11pt;break-after:avoid}table{font-size:8pt}thead{display:table-header-group}tr,figure,pre{break-inside:avoid}img{max-height:65mm}a{color:inherit;text-decoration:none}code,pre{font-size:8.2pt}figure+p{font-size:9pt}}'''
for name in ['Research-Paper-01-Stateful-Prefiltering','Research-Paper-02-Exact-Delta-Inference']:
    text=(OUT/(name+'.md')).read_text()
    page='<!doctype html><html lang="en"><meta charset="utf-8"><title>'+name+'</title><style>'+css+'</style><body>'+render(text)+'</body></html>'
    (OUT/(name+'.html')).write_text(page)
    assert '{{' not in text
print('Research drafts generated; figures and numerical tables use saved physical measurements.')