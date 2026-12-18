# Exact Stateful Delta Inference for a Quantized Neural Classifier on Kintex-7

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

| Sequence | Frames/run | Ordinary cycles | Incremental cycles | Cycle ratio |
| --- | --- | --- | --- | --- |
| heldout-independent | 1797 | 5,178,301 | 5,810,357 | 0.891219x |
| identical-repeat | 128 | 20,654 | 20,622 | 1.001552x |
| single-pixel-changes | 256 | 1,028,276 | 191,984 | 5.356051x |
| progressive-drawing | 520 | 495,444 | 245,224 | 2.020373x |
| extreme-transitions | 4 | 11,116 | 15,264 | 0.728249x |

![Cycle ratios for every sequence.](figures/classifier-cycle-ratios.svg)

Figure 1. Physical ordinary/incremental cycle ratios. Values below the dashed equality line mean incremental execution is slower. All measured scenarios are shown, including unfavorable controls.

### 6.1 Sparse pixel changes

The single-pixel sequence takes 1,028,276 ordinary cycles versus 191,984 incremental cycles, a 5.356051x ratio. At nominal 50 MHz this is 20.566 ms versus 3.840 ms of internal compute. The operation counts explain why input sparsity does not translate directly into equally large network-wide savings:

| Layer | Ordinary MACs | Incremental MACs | Operation-count ratio |
| --- | --- | --- | --- |
| Input to hidden | 414560 | 9120 | 45.456x |
| Hidden to output | 61050 | 52440 | 1.164x |
| Total | 475610 | 61560 | 7.726x |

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

[R3] E. Alpaydin and C. Kaynak. Optical Recognition of Handwritten Digits [Dataset]. UCI Machine Learning Repository, 1998. [DOI](https://doi.org/10.24432/C50P49). Dataset license: CC BY 4.0. [Preserved attribution](../incremental-ml-v1/data/ATTRIBUTION.md). The dataset authors do not endorse this project.

[A1] [Physical summary, including all 30 runs](../incremental-ml-v1/artifacts/physical-summary.json); [raw physical packets](../incremental-ml-v1/logs/physical-tests.log); [verification record](../incremental-ml-v1/artifacts/VERIFIED.json).

[A2] [Training metrics](../incremental-ml-v1/model/training-metrics.json); [training/export source](../incremental-ml-v1/tools/train_export.py); [integer model](../incremental-ml-v1/model/model.json); [scenario descriptors](../incremental-ml-v1/model/scenarios.json).

[A3] [Rust reference log](../incremental-ml-v1/logs/rust-reference.log); [unit tests](../incremental-ml-v1/logs/rust-tests.log); [RTL replay](../incremental-ml-v1/logs/simulation.log); [UART simulation](../incremental-ml-v1/logs/transport-simulation.log); [fault tests](../incremental-ml-v1/logs/fault-simulation.log).

[A4] [Engine RTL](../incremental-ml-v1/rtl/ml_engine.v); [complete method and protocol](../incremental-ml-v1/README.md); [routing report](../incremental-ml-v1/artifacts/routing.json); [programming log](../incremental-ml-v1/logs/program.log).

Original-code distribution licensing remains undecided. Primary literature was checked during preparation on 26 October 2026. External published speedups are not treated as directly comparable measurements.
