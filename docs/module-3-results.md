# Module 3 Results: Plaintext DistilBERT Baseline and Linear Layer

## 1. Purpose

This module gives us the **plaintext reference** that the encrypted prototype is compared against:

- how accurate DistilBERT is on SST-2 without encryption,
- how long plaintext inference takes,
- the exact linear operation `Y = XW + b` that we encrypt, with its real inputs and weights.

## 2. Setup

| Item | Value |
|---|---|
| Model | `distilbert/distilbert-base-uncased-finetuned-sst-2-english` |
| Dataset | GLUE SST-2, validation split (872 labelled sentences) |
| Labels | 0 = negative, 1 = positive |
| Hardware | Apple Silicon Mac (arm64), CPU only, 4 PyTorch threads |
| Software | Python 3.10.6, PyTorch 2.14.1, NumPy 2.2.6, Transformers 5.20.2, Datasets 5.2.0 |
| Batch size | 32 (for the batched timing) |
| Max sequence length | 128 tokens |

The validation split is used because the GLUE test split has hidden labels.

## 3. Plaintext baseline results

Source: `experiments/ai_results/plaintext_baseline_summary.csv`

| Metric | Value |
|---|---|
| Sentences evaluated | 872 |
| Accuracy | **0.91055** (794 of 872 correct) |
| Total tokenization time | 0.0345 s |
| Total model time (batched) | 3.599 s |
| Average model time per sentence (batched) | 4.127 ms |
| Single-sentence latency, mean (100 sentences) | 14.066 ms |
| Single-sentence latency, median | 14.196 ms |
| Single-sentence latency, std. deviation | 1.311 ms |

The accuracy agrees with the 91.1% reported on the model's Hugging Face card for this dataset.

Single-sentence latency includes tokenization and is the fair comparison for encrypted inference, because the
encrypted prototype handles one input at a time. Batched time is shown for reference only.

Per-sentence predictions, logits and correctness are in `plaintext_predictions.csv`.

## 4. The linear layer we encrypt

Chosen operation: the final classification layer, `model.classifier`, a linear layer from 768 inputs to 2 outputs.

- `X` (872 x 768): the 768-dimensional vector fed to the classifier for each sentence (captured with a forward hook).
- `W` (768 x 2) and `b` (2): the layer's weights and bias. PyTorch stores the weight as 2 x 768, so it is transposed.
- `Y = XW + b` (872 x 2): the two logits (negative, positive). The prediction is the larger one.

Why this layer: it has exactly the `XW + b` form from the project plan, it is small enough for CKKS, and its output decides
the predicted label, so we can test whether encryption noise changes a prediction.

Source: `experiments/ai_results/linear_layer_summary.csv` and `classifier_head_data.npz` (keys `X`, `W`, `b`, `Y_plain`, `labels`).

| Check or measurement | Value |
|---|---|
| Max difference between our `XW + b` and the model's logits | 4.161e-06 |
| Accuracy using our `Y = XW + b` | 0.91055 |
| Plaintext `XW + b` time, one example | 0.001321 ms |

The small difference comes from float32 (model) versus float64 (our NumPy check). Predictions from our computation
agree with the model's on all 872 sentences. For the encrypted comparison, the relevant plaintext cost is the
0.0013 ms for this operation, not the 14 ms for the whole model.

### Value ranges (useful for choosing CKKS parameters)

| Quantity | Range |
|---|---|
| Input features `X` | 0 to 2.39 (mean 0.33); all non-negative |
| Weights `W` | about -0.073 to +0.073 |
| Bias `b` | about +-0.0002 |
| Logits `Y` | -4.40 to +4.79 |
| Gap between the two logits | smallest 0.064, median 7.59 |

## 5. What this means for the encrypted experiments

- **Accuracy target:** the encrypted pipeline should reproduce 0.91055 on the same 872 sentences.
- **Prediction safety margin:** the closest pair of logits differs by 0.064. In Khushboo's precision experiment the
  largest measured numerical errors were about 7e-8 (scale 40) and 5e-11 (scale 50). Those errors are roughly
  a million times smaller than the closest gap, so CKKS noise is not expected to change any prediction. This is a rough comparison:
  those errors were measured on other small computations, not on this layer, so it must be confirmed with the real
  encrypted run in Modules 5 and 6.
- **Timing comparison:** compare the encrypted linear layer against 0.0013 ms, and report the 14 ms whole-model figure
  separately for context.

## 6. Notes and limitations

- Timings are from one machine with four CPU threads and will vary between runs and computers.
- During `linear_layer.py`, NumPy printed `RuntimeWarning: divide by zero / overflow / invalid value` messages. They appear to be
  false alarms from matrix multiplication on Apple Silicon: all saved values are finite, a second computation of `Y` with
  a different method agrees to about 1e-14, and the results match the model.
- The encrypted layer uses the classifier head only; the rest of DistilBERT runs in plaintext, so this does not show
  that a full Transformer can be run under encryption (see `paper-notes.md` for what NEXUS does).

## 7. Reproducing

```bash
python3 -m venv .venv-plaintext
source .venv-plaintext/bin/activate
pip install -r requirements-plaintext.txt
python src/plaintext/distilbert_baseline.py
python src/plaintext/linear_layer.py
```

Outputs are written to `experiments/ai_results/`.

## 8. Files

| File | Contents |
|---|---|
| `src/plaintext/load_dataset.py` | Loads SST-2 |
| `src/plaintext/distilbert_baseline.py` | Runs DistilBERT, records accuracy and timing |
| `src/plaintext/linear_layer.py` | Extracts `X`, `W`, `b`, `Y` for the classifier layer |
| `experiments/ai_results/plaintext_predictions.csv` | Per-sentence predictions and logits |
| `experiments/ai_results/plaintext_baseline_summary.csv` | Accuracy and timing summary |
| `experiments/ai_results/linear_layer_summary.csv` | Layer check and plaintext timing |
| `experiments/ai_results/classifier_head_data.npz` | Arrays for the encrypted prototype |
