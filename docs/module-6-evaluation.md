# Module 6 Evaluation: Accuracy, Performance and Security

This document brings together the evaluation of the encrypted classifier layer (`Y = XW + b`, DistilBERT on SST-2, CKKS with OpenFHE).
Every number comes from a result file in the repository; `experiments/module_6_evaluation/module6_summary_table.csv` lists each value with its source.
The graphs are in `experiments/module_6_evaluation/figures/`.

## 1. Answers to the research questions

| Question | Answer |
|---|---|
| **RQ1: Accuracy.** Does encryption change the model's output? | No. All 872 predictions are unchanged and accuracy is identical (0.91055). The largest logit error is 8.27e-12, about 7.8 billion times smaller than the smallest gap between the two logits (0.064). |
| **RQ2: Performance.** What does encryption cost? | One encrypted sample takes about 1.02 s, 82% of it on the server, and sends about 2.6 MB. That is roughly 73 times the time of the whole plaintext DistilBERT (14.1 ms) and about 47,000 times the plaintext classifier layer alone (0.022 ms). Memory grows by about 92 MB. |
| **RQ3: Security and privacy.** What is protected, and what leaks? | The server never sees the input or the secret key, under the semi-honest model and standard CKKS assumptions. Ciphertext sizes were identical for all 872 samples and server time showed no dependence on sentence length or label. Dimensions, parameters, request count and timing remain visible, and a malicious server is not covered. |

## 2. What was measured

| Item | Detail |
|---|---|
| Encrypted operation | The final classifier layer (768 inputs, 2 outputs), computed on ciphertext by the server with plaintext weights |
| Samples | All 872 SST-2 validation sentences, one at a time, one set of keys for the whole run |
| CKKS settings | OpenFHE, multiplicative depth 2, scaling modulus size 50, ring dimension 16384, security level `HEStd_128_classic` |
| Plaintext reference | Module 3 results (`classifier_head_data.npz`, `plaintext_baseline_summary.csv`) |
| Where it ran | Encrypted timings and memory: Khushboo's setup. The project runs OpenFHE in Docker with x86-64 emulation on Apple Silicon (`PROJECT_PLAN.md`, Section 9), which is slower than native hardware. Plaintext DistilBERT timing: Dhruv's Mac. Timings from different machines are only roughly comparable |

## 3. Accuracy (RQ1)

| Metric | Value |
|---|---|
| Samples compared | 872 |
| Predictions changed | 0 |
| Plaintext accuracy | 0.91055 (794 of 872) |
| Decrypted accuracy | 0.91055 (794 of 872) |
| Mean absolute error | 1.84e-12 |
| Maximum absolute error | 8.27e-12 |
| Smallest gap between the two plaintext logits | 0.0642 |

Details and graphs: `docs/module-5-evaluation.md`.

### Effect of the CKKS configuration (Module 4 experiments, collected in `parameter_comparison.csv`)

#### Precision experiments

We repeated a fixed 4 x 4 matrix multiplication five times per scaling size, with fresh keys for each run.
The last column averages the largest absolute error from each of those five runs.

| Scaling size | Mean computation time | Average error | Mean of per-run maxima |
|---|---:|---:|---:|
| 40 bits | 2.67 s | 3.10e-08 | 7.23e-08 |
| 50 bits | 2.77 s | 2.37e-11 | 5.25e-11 |
| 55 bits | 2.64 s | 9.61e-13 | 2.14e-12 |

Raising the scaling size from 40 to 55 bits reduced average matrix error by a factor of about 32,000.
Mean computation time ranged from 2.64 to 2.77 seconds. We evaluated the actual classifier only at 50 bits.

Graph: `figures/error_vs_scaling_size.png`.

#### Matrix scaling experiments

Each row describes one run. The last column gives the largest absolute error in that run.

| Matrix size | Computation time | Average error | Maximum error |
|---|---:|---:|---:|
| 4 x 4 | 2.62 s | 3.43e-11 | 1.08e-10 |
| 8 x 8 | 29.05 s | 8.03e-11 | 2.53e-10 |

Quadrupling the number of matrix elements increased computation time about elevenfold.
Both experiments used ring dimension 16384 and `HEStd_128_classic`. We did not vary the ring dimension or depth.

## 4. Performance (RQ2)

### Time per sample (872 samples)

| Stage | Mean | Median | Standard deviation |
|---|---:|---:|---:|
| Encryption | 0.064 s | 0.065 s | 0.009 s |
| Server computation | 0.840 s | 0.833 s | 0.106 s |
| Decryption | 0.118 s | 0.119 s | 0.011 s |
| **One sample, end to end** | **1.022 s** | 1.019 s | 0.116 s |

The server computation is 82% of the time. One-time costs: context creation 0.084 s and key generation 0.439 s.
The time per sample rose slowly during the run (about 0.94 s for the first 100 samples, 1.06 s for the last 100), which points to a
machine effect rather than anything about the inputs.

Graphs: `figures/performance_breakdown.png`, `figures/timing_distribution.png`.

### Overhead compared with plaintext

| Computation | Time per sample | Encrypted layer is slower by |
|---|---:|---:|
| Plaintext whole DistilBERT (one sentence, Module 3) | 14.07 ms | about 73 times |
| Plaintext classifier layer, per-sample loop (Khushboo's measurement) | 0.0215 ms | about 47,000 times |
| Plaintext classifier layer, one call repeated (Module 3) | 0.0013 ms | about 770,000 times |

The headline comparison for the layer uses the per-sample loop, because it processes the 872 different samples in turn, as the encrypted run does.
The repeated single call is a lower bound (it benefits from warm caches and has almost no Python overhead).
Only the last layer is encrypted, so a fully encrypted model would cost far more.

Graph: `figures/overhead_comparison.png`.

### Data sent

| Message | Size |
|---|---:|
| Encrypted input (one ciphertext) | 1,049,681 bytes (about 1.05 MB) |
| Encrypted output (both logits) | 1,575,486 bytes (about 1.58 MB) |
| Per request, both directions | about 2.63 MB |
| Plaintext input for comparison | 768 values (a few kilobytes) |

These sizes cover the ciphertexts only. The separate-process test also writes the CKKS context, EvalSum keys, key tag, plaintext weights and bias to the request directory.

### Memory

| Stage | Average process memory |
|---|---:|
| Start | 108 MB |
| After context creation | 115 MB |
| After key generation | 193 MB |
| During inference (after encryption, server computation, decryption) | 198 MB (peak 200 MB) |

Key generation adds about 78 MB, and the whole run peaks about 92 MB above the starting point. Memory stayed flat over the 872 samples, so there is no sign of a leak.

On each run, `make_module6_figures.py` groups the raw readings in `memory_usage.csv` by stage and writes
the count, mean, minimum and maximum to `memory_usage_summary.csv`. The table and `figures/memory_by_stage.png`
use the newly computed values.

## 5. Security and privacy (RQ3)

### What is protected
- **Input confidentiality.** The client encrypts the feature vector before passing it to the server. We rely on the semi-honest model and the assumptions in [the threat model](threat-model.md).
- **Key secrecy.** In `serialization_process_test.py`, the server receives the ciphertext, CKKS context, EvalSum evaluation keys,
  key tag, plaintext weights and bias for sample 0. The public key, secret key and EvalMult evaluation key stay with the client.
- **Output confidentiality.** The result returns encrypted and is decrypted only on the client. This also avoids the situation studied by Li and Micciancio,
  where an attacker who sees decrypted CKKS results can recover the key, because the server never sees a decrypted value.

### Metadata leakage measured in the run

| Observation | Result |
|---|---|
| Distinct input ciphertext sizes across 872 samples | 1 (always 1,049,681 bytes) |
| Distinct output ciphertext sizes | 1 (always 1,575,486 bytes) |
| Rank correlation of server time with sentence length | -0.016 |
| Rank correlation of server time with the label | -0.007 |
| Rank correlation of server time with sample number | +0.655 |

For 872 samples, a correlation beyond about +-0.066 would be statistically notable. Sizes do not depend on the input, and server time shows no dependence on
sentence length or label. The correlation with sample number is the slow upward drift described in Section 4, a machine effect. This is evidence, not proof:
a timing channel too small to see in this noise would not appear here.

What the server can still learn: the CKKS parameters, that the data fits in one ciphertext (the dimension class), which computation is requested,
the number of requests and when they arrive. It also knows the weights, because model privacy is not a goal.

### Limitations of the security evaluation
- Only a semi-honest server is considered. A malicious server could return a wrong ciphertext and the client would not detect it.
- Model privacy is not protected: the server holds the weights in plaintext.
- CKKS evaluation keys rely on a circular-security assumption in addition to RLWE (see `threat-model.md`, A6). We state it and do not prove it.
- The security level is the one OpenFHE reports for its parameter choice. We did not independently verify it.
- The separate-process test covers one sample; the 872-sample run calls the server function inside the client's process.
- Side channels in the library or hardware, and metadata such as timing and request counts, are not hidden.
- This project does not prove the security of CKKS or of the complete application.

## 6. Limitations of the evaluation

- One layer, one model, one dataset, one set of CKKS parameters in the main run.
- Performance depends on the hardware, and the encrypted and plaintext timings come from different machines.
- Single-sample processing only; batching several inputs in one ciphertext was not evaluated.
- The CKKS configuration comparison varies only the scaling size and the matrix size.

## 7. Reproducing the numbers

For the committed outputs, use the comparison environment in [README Section 10](../README.md#10-quick-check-with-saved-results) and run these commands from the repository root.

```bash
python src/plaintext/compare_secure_results.py --require-all --plots   # accuracy
python src/secure_inference/parameter_comparison.py                    # saved parameter results
python src/plaintext/make_module6_figures.py                           # graphs and summary table
```

For new classifier measurements and the separate-process test, follow [README Section 11](../README.md#11-fresh-classifier-run).
