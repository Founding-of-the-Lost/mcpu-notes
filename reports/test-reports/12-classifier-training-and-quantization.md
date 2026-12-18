# Classifier training and quantization

Report 12 | **Offline CPU training and held-out evaluation** | Experiments recorded: 2026-10-26

## Question

Can a small trained model retain useful accuracy under FPGA integer arithmetic?

## Method

64->32 ReLU->10 MLP. Official UCI split:3823 training examples from 30 writers;1797 test examples from 13 different writers. Seed 1729; training-only early stopping/scales. CPU training. Signed 8-bit weights;32-bit biases/sums/scores. Hidden=clamp(max(sum,0)>>5,0,255); lowest-index class tie break.

## Results

Float **1724/1797=95.94%**; integer **1722/1797=95.83%**, two fewer correct overall.141 training iterations. Worst-case accumulator absolute bounds 30053/320224, within signed 32 bits. Python 3.14.4, NumPy 2.5.4, scikit-learn 1.9.1. Dataset archive SHA256: `0d7b054fea010270e9b3f06411c654c5e59547732ad626381980baffe0a23fb0`.

## Interpretation and limits

Held-out data did not train weights or calibrate scales. One model/seed, not FPGA training or large-model acceleration. Partial drawings/perturbations unscored. UCI CC BY 4.0 attribution/DOI retained. No external neural-framework RTL imported.

## Evidence

- [training-metrics.json](../incremental-ml-v1/model/training-metrics.json)
- [train_export.py](../incremental-ml-v1/tools/train_export.py)
- [ATTRIBUTION.md](../incremental-ml-v1/data/ATTRIBUTION.md)
- [model.json](../incremental-ml-v1/model/model.json)

Prepared from existing saved records; this reporting task did not rerun the experiment. Historical README statements about the currently loaded image are superseded by the latest recorded incremental-ml-v1 image.
