# Module 5 Evaluation: Encrypted vs Plaintext Classifier Output

All accuracy numbers come from `dhruv-modules/experiments/ai_results/module5_comparison_summary.csv`, produced by running
`compare_secure_results.py` on `experiments/secure_inference/decrypted_logits.csv` (all 872 samples). All performance numbers come from
`experiments/secure_inference/secure_inference_performance.csv` and `secure_inference_performance_summary.csv`.

## 1. Dataset and input information

| Item | Value |
|---|---|
| Task | SST-2 sentiment classification (0 = negative, 1 = positive) |
| Model | `distilbert/distilbert-base-uncased-finetuned-sst-2-english` |
| Samples | GLUE SST-2 validation split, 872 sentences, all evaluated |
| Encrypted operation | Final classifier layer `Y = XW + b` (768 inputs, 2 outputs) |
| Input `X` | 768-dimensional vectors from Module 3, values 0 to 2.39 |
| Reference output `Y_plain` | Plaintext logits from Module 3 (`classifier_head_data.npz`) |
| CKKS configuration | OpenFHE CKKS, multiplicative depth 2, scaling modulus size 50, ring dimension 16384 (printed by the client). The 768 values are padded to 1024 slots; the server multiplies by the plaintext weights, sums the slots and adds the bias |
| Security level | `HEStd_128_classic`, the OpenFHE default for these parameters, as reported in the Module 4 experiments. The Module 5 client does not print it |

Only the final linear layer is evaluated under encryption. The earlier DistilBERT layers that produce `X` run in plaintext.

## 2. How the comparison works

1. The client decrypts the server's result and saves `sample_index, logit_0, logit_1` to `decrypted_logits.csv` (17 significant digits, so file rounding does not add error).
2. `compare_secure_results.py` checks the file (required columns, no duplicates or NaN values, valid index range, row count).
3. Rows are matched to `Y_plain` and `labels` by `sample_index`.
4. It computes the metrics below and writes `module5_comparison.csv` (one row per sample) and
   `module5_comparison_summary.csv` (the totals).

| Metric | Definition |
|---|---|
| Mean absolute error (MAE) | Average of `abs(Y_plain - Y_decrypted)` over all logit values |
| Maximum absolute error | Largest `abs(Y_plain - Y_decrypted)` over all logit values |
| Prediction agreement | Share of samples where the plaintext and decrypted logits give the same predicted class (index of the larger logit) |
| Plaintext / decrypted accuracy | Predictions compared with the SST-2 labels |
| Smallest logit gap | Smallest `abs(logit_1 - logit_0)` in the plaintext results. A prediction can only flip if the error is larger than half this gap |

## 3. Numerical error

| Metric | Value |
|---|---|
| Mean absolute error | 1.84e-12 |
| Mean absolute error, logit_0 / logit_1 | 1.81e-12 / 1.87e-12 |
| Maximum absolute error | 8.27e-12 |
| Root mean squared error | 2.31e-12 |

Graph: `dhruv-modules/experiments/ai_results/module5_plots/error_distribution.png`.

For comparison, the Module 4 precision experiment reported average errors of about 3.1e-8 (scaling size 40),
2.4e-11 (size 50) and 9.6e-13 (size 55) (maximum errors 7.2e-8, 5.2e-11 and 2.1e-12). The Module 5 error at size 50 is about ten times
smaller than the Module 4 average at size 50. The two experiments compute different things (a 4 x 4 matrix multiplication on small fixed values versus this 768-term dot product), so the numbers are not directly comparable, and we did not investigate the difference.

## 4. Prediction agreement

| Metric | Value |
|---|---|
| Samples compared | 872 |
| Predictions matching | 872 |
| Prediction agreement | 100% |
| Predictions changed | 0 |

Graph: `module5_plots/prediction_agreement.png`.

## 5. Classification accuracy

| | Accuracy |
|---|---|
| Plaintext (Module 3 baseline) | 0.91055 (794 of 872) |
| Decrypted (CKKS) | 0.91055 (794 of 872) |
| Difference | 0 |

Graph: `module5_plots/accuracy_comparison.png`.

## 6. Plaintext vs decrypted logits

Graph: `module5_plots/logits_plain_vs_decrypted.png`. All 872 points for both logits lie on the diagonal; no sample deviates visibly.

## 7. Performance of the encrypted classifier layer

Measured by `src/secure_inference/client.py` over all 872 samples (one sample at a time, same keys throughout).

| Stage | Mean | Median | Min | Max |
|---|---:|---:|---:|---:|
| Encryption | 0.064 s | 0.065 s | 0.045 s | 0.170 s |
| Server computation (multiply, sum slots, add bias) | 0.840 s | 0.833 s | 0.669 s | 1.647 s |
| Decryption | 0.118 s | 0.119 s | 0.091 s | 0.240 s |
| **One sample, end to end** | **1.022 s** | 1.019 s | 0.826 s | 1.858 s |

| One-time and size measurements | Value |
|---|---|
| Context creation | 0.084 s |
| Key generation | 0.439 s |
| Input ciphertext size | 1,049,681 bytes (about 1.05 MB) |
| Output ciphertext size (both logits) | 1,575,486 bytes (about 1.58 MB) |
| Total time for 872 samples | 908.1 s (includes the time spent measuring ciphertext sizes; the per-sample times add up to 891.0 s) |

The server computation is the largest part of the cost: about 82% of each sample's time.

**Comparison with plaintext (Module 3).** Plaintext DistilBERT took about 14.1 ms per sentence (the whole model) and the plaintext
`XW + b` alone took about 0.0013 ms. One encrypted sample takes about 1.02 s, which is roughly 70 times the whole plaintext model and
roughly 770,000 times the plaintext linear layer alone. The encrypted part only covers the last layer, so a fully encrypted model
would cost far more. These timings come from different machines (the encrypted run on Khushboo's setup, the plaintext baseline on
Dhruv's Mac), so treat the ratios as rough.

## 8. Main observations

- Encrypted computation changed no prediction. All 872 decrypted predictions match the plaintext ones, and accuracy is identical.
- The largest error (8.3e-12) is about 7.8 billion times smaller than the smallest gap between the two plaintext logits
  (0.064). A prediction would only flip if the error were many orders of magnitude larger, so with these parameters
  CKKS noise is not a practical risk to accuracy for this layer.
- This answers the accuracy question (RQ1) for the classifier head at scaling size 50. We did not vary the scaling size
  in Module 5, so we cannot say how smaller sizes behave on this layer; Module 4 shows larger errors at size 40.
- The price of this accuracy is time and data: about one second and 2.6 MB of ciphertext traffic per sample, compared with
  microseconds for the plaintext layer. This is the accuracy-versus-performance trade-off at the heart of the project (RQ2):
  accuracy was fully preserved, performance was not.

## 9. Limitations

- Only the final classifier layer is encrypted. The earlier layers, and all non-linear parts such as GELU, Softmax and LayerNorm, run in plaintext.
- One model, one dataset (SST-2 validation), one set of CKKS parameters and one machine for the encrypted run.
- The main 872-sample run (`client.py`) calls the server function inside the same Python process. A separate-process test
  (`serialization_process_test.py`) passes for one sample: the server process receives only the serialized context, the encrypted
  input, the evaluation keys and the model weights, and never the secret key. The full evaluation was not repeated that way.
- The same keys are reused for all 872 samples.
- The comparison measures numerical accuracy only. It does not prove security (see `threat-model.md`).
- The server holds the weights in plaintext, so model privacy is not evaluated.
- Metadata such as ciphertext sizes, timing and request counts is not hidden.
- A malicious server returning wrong results would not be detected by this evaluation.
- Timings depend on the hardware and were measured on a different machine from the plaintext baseline.
