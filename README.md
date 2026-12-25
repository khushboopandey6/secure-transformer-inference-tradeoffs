# Evaluating the Accuracy–Security–Performance Trade-offs in Non-Interactive Secure Transformer Inference

## 1. About the Project

This project explores how Homomorphic Encryption (HE) can protect user data while performing selected Transformer-related computations.

Normally, when we send text to an AI model hosted on a server, the server receives our input in plaintext. This can create privacy concerns, especially when the input contains personal or sensitive information.

Homomorphic Encryption allows certain mathematical operations to be performed directly on encrypted data. This means a server can process encrypted numerical values without directly seeing the original input.

In this project, we use **CKKS Homomorphic Encryption with OpenFHE** to build and evaluate a client-server encrypted inference prototype.

We use **DistilBERT and the SST-2 sentiment classification dataset** to establish a plaintext baseline and evaluate encrypted classifier-head computation.

Our main goal is to understand the trade-offs between:

- **Accuracy:** How closely encrypted computation matches plaintext results.
- **Security:** How encrypted computation protects input data from the server.
- **Performance:** How encryption affects execution time, memory usage, and communication overhead.

> Our project is inspired by NEXUS, but we do not claim to reproduce the complete NEXUS system. We focus on implementing and evaluating selected Transformer-related computations.

## 2. Final Project Presentation

**Final Project Video:**

[Watch Our Final Project Presentation](https://drive.google.com/file/d/1NWR9rP8GPGp0_5oCG8gPdwdWy8TkQfHt/view?usp=sharing)

## 3. Research Questions

Our project focuses on three main research questions.

### RQ1: Accuracy

How does CKKS-based encrypted computation affect numerical accuracy and prediction quality compared with plaintext computation?

We compare plaintext results with decrypted encrypted results and measure numerical approximation error and prediction agreement.

### RQ2: Performance

What computational and resource overhead does Homomorphic Encryption introduce?

We measure:

- Key generation time.
- Encryption time.
- Encrypted computation time.
- Decryption time.
- Ciphertext size.
- Memory usage.
- Plaintext versus encrypted execution time.

### RQ3: Security and Privacy

What privacy guarantees does our client-server CKKS workflow provide, and what information may still be exposed to an honest-but-curious server?

We study:

- Client-side encryption.
- Secret-key protection.
- Server-side encrypted computation.
- IND-CPA confidentiality.
- CKKS and RLWE-related security assumptions.
- Possible metadata leakage.
- Limitations of Homomorphic Encryption.

## 4. Related Research: NEXUS

Our project is inspired by the research paper:

**NEXUS: Secure Transformer Inference Made Non-interactive.**

NEXUS explores privacy-preserving Transformer inference using Homomorphic Encryption.

We studied this work to understand how encrypted computation can be applied to Transformer models.

Our implementation has a smaller scope. We focus on:

1. Building a CKKS prototype using OpenFHE.
2. Experimenting with encrypted scalar, vector, and matrix operations.
3. Measuring numerical approximation error.
4. Measuring encryption, computation, and decryption overhead.
5. Implementing a client-server encrypted inference workflow.
6. Evaluating selected Transformer-related linear computation.
7. Comparing plaintext and encrypted results.

We are not implementing a new encryption scheme or claiming to reproduce the complete NEXUS system.

## 5. Connection to Our Cryptography Course

Our implementation connects with provable security concepts covered in our cryptography course.

The main concepts relevant to our project are:

- **Computational Security:** Understanding why an attacker should not be able to recover the original plaintext using realistic computational resources.
- **Security Reductions and Hardness Assumptions:** Understanding how cryptographic security relates to underlying mathematical problems.
- **IND-CPA Confidentiality:** Understanding the confidentiality objective of encryption against chosen-plaintext attacks.
- **Homomorphic Encryption:** Understanding how computations can be performed on encrypted values.
- **Correctness:** Checking whether decrypting an encrypted computation produces a result close to the expected plaintext result.

CKKS relies on lattice-related cryptographic constructions and RLWE-related hardness assumptions.

Our experiments demonstrate functionality, numerical accuracy, and performance. They do not independently prove the cryptographic security of CKKS.

## 6. Client-server architecture

The diagram shows the one-sample, separate-process test.

The client encrypts the input, the server performs selected encrypted computations, and the client decrypts the returned result.

```text
                    CLIENT
          ---------------------------
          1. Prepare numerical input
          2. Create CKKS context
          3. Generate keys
          4. Encrypt input
          5. Keep secret key locally
          ---------------------------
                      |
                      |
                Encrypted Input
                      |
                      v
                    SERVER
          ---------------------------
          6. Receive encrypted input
          7. Restore CKKS context
             and EvalSum keys
          8. Perform encrypted
             computation
          9. Return encrypted output
          ---------------------------
                      |
                      |
                Encrypted Output
                      |
                      v
                    CLIENT
          ---------------------------
          10. Decrypt result
          11. Compare with plaintext
              result
          ---------------------------
```

### What the server receives

The client generates the keys locally. In the separate-process test, it writes the encrypted input, CKKS context, EvalSum evaluation keys, key tag, plaintext classifier weights and bias to a temporary directory for the server. The public key, secret key and EvalMult evaluation key stay with the client. The server returns two encrypted logits for the client to decrypt.

## 7. AI/ML Component

We use the following AI/ML components:

| Component | Technology |
|---|---|
| Transformer Model | DistilBERT |
| Dataset | SST-2 |
| Task | Sentiment Classification |
| Plaintext Baseline | DistilBERT classifier |
| Encrypted Computation | CKKS |
| HE Library | OpenFHE |
| Linear Operation | Y = XW + b |

A standard DistilBERT model cannot simply run unchanged on CKKS ciphertext.

Transformer models contain operations such as:

- Matrix multiplication.
- Attention.
- Softmax.
- GELU.
- Layer normalization.

Some of these operations require special approximations and additional Homomorphic Encryption techniques.

Therefore, our implementation focuses on selected Transformer-related computation, particularly the classifier-head linear operation.

**Important scope limitation:** We evaluate encrypted classifier-head inference using the prepared DistilBERT SST-2 classifier data. We do not claim that the entire DistilBERT model runs on encrypted input.

## 8. Tools and Technologies

| Component | Technology |
|---|---|
| Programming Language | Python |
| Containerization | Docker |
| Operating System | Ubuntu 24.04 |
| Encryption Library | OpenFHE |
| HE Scheme | CKKS |
| AI/ML Model | DistilBERT |
| Dataset | SST-2 |
| Numerical Operations | NumPy |
| Data Processing | Pandas |
| Visualization | Matplotlib |
| Version Control | Git and GitHub |
| Experiment Results | CSV |
| Documentation | Markdown |
| Development Environment | MacBook Air with Docker |

### Why Are We Using Docker?

Our development machine is a MacBook Air with Apple Silicon (`arm64`).

We initially faced an issue installing the OpenFHE Python package in the ARM64 environment.

To resolve this, we used an x86-64 Docker container with platform emulation.

Our environment details:

```text
Python: 3.12.3
OpenFHE: 1.5.1.0.24.4
Docker: 29.10.1
Container OS: Ubuntu 24.04
Architecture: x86-64 emulation
```

We follow a local-first approach and do not use AWS EC2 for this prototype.

## 9. Project Structure

The main scripts, environment files and results are organized as follows.

```text
secure-transformer-inference-tradeoffs/
│
├── README.md
├── requirements.txt
├── requirements-plaintext.txt
├── requirements-openfhe.txt
│
├── docs/
│   ├── module-4-results.md
│   ├── module-5-evaluation.md
│   └── module-6-evaluation.md
│
├── src/
│   ├── plaintext/
│   │   ├── distilbert_baseline.py
│   │   ├── linear_layer.py
│   │   ├── load_dataset.py
│   │   ├── compare_secure_results.py
│   │   ├── make_dummy_decrypted_logits.py
│   │   └── make_module6_figures.py
│   │
│   └── secure_inference/
│       ├── client.py
│       ├── server.py
│       ├── protocol.py
│       ├── memory_usage.py
│       ├── plaintext_performance.py
│       ├── parameter_comparison.py
│       ├── serialization_server.py
│       ├── serialization_test.py
│       └── serialization_process_test.py
│
└── experiments/
    ├── ai_results/
    │   ├── classifier_head_data.npz
    │   ├── linear_layer_summary.csv
    │   ├── module5_comparison.csv
    │   ├── module5_comparison_summary.csv
    │   ├── plaintext_baseline_summary.csv
    │   ├── plaintext_predictions.csv
    │   └── module5_plots/
    │
    ├── secure_inference/
    │   ├── decrypted_logits.csv
    │   └── secure_inference_performance.csv
    │
    └── module_6_evaluation/
        ├── memory_usage.csv
        ├── memory_usage_summary.csv
        ├── plaintext_performance.csv
        ├── parameter_comparison.csv
        ├── module6_summary_table.csv
        └── figures/
```

The experiment directories also contain additional result files and figures generated during the project.

## 10. Quick check with saved results

Use a fresh checkout for each workflow. The scripts write CSVs and plots under `experiments/`. Run commands from the repository root.

```bash
git clone https://github.com/khushboopandey6/secure-transformer-inference-tradeoffs.git
cd secure-transformer-inference-tradeoffs
```

To check the saved logits and regenerate the comparison tables and nine plots, use Python 3.12 with NumPy and Matplotlib. This path works without downloading a model or installing Docker or OpenFHE.

```bash
python3.12 -m venv .venv-compare
source .venv-compare/bin/activate
python -m pip install -r requirements.txt
python src/plaintext/compare_secure_results.py --require-all --plots
python src/secure_inference/parameter_comparison.py
python src/plaintext/make_module6_figures.py
deactivate
```

For the committed data, expect 872 matching predictions and 794 correct labels (91.06% accuracy) for both paths. The Module 6 script rebuilds the memory summary from the raw readings before generating the table and figures.

## 11. Fresh classifier run

### A. Prepare the plaintext data on the host

Use a separate environment for the full DistilBERT baseline. The first run downloads the model and SST-2 validation data. The second script writes `experiments/ai_results/classifier_head_data.npz`, which the encrypted client reads. To use the committed classifier inputs, skip to step B.

```bash
python3.12 -m venv .venv-plaintext
source .venv-plaintext/bin/activate
python -m pip install -r requirements-plaintext.txt
python src/plaintext/distilbert_baseline.py
python src/plaintext/linear_layer.py
deactivate
```

### B. Set up OpenFHE

The pinned OpenFHE wheel targets CPython 3.12 on x86-64 Linux. On Apple Silicon, start Docker Desktop and run this command in the host terminal. The mounted directory shares the inputs and results with the host.

```bash
docker run --rm -it --platform linux/amd64 -v "$PWD:/workspace" -w /workspace ubuntu:24.04 bash
```

In the Ubuntu container, install the dependencies. Keep this shell open for step C.

```bash
apt-get update
apt-get install -y --no-install-recommends python3 python3-venv ca-certificates libgomp1 libstdc++6
python3 -m venv /tmp/openfhe-env
source /tmp/openfhe-env/bin/activate
python -m pip install -r requirements-openfhe.txt
python -m pip check
python -c "import numpy, openfhe, psutil"
```

### C. Test one example and run the encrypted classifier

Run these modules from `/workspace` in the container. Both serialization tests use sample 0. The first runs in one process and the second starts a separate server process. Check for `PASSED` in both outputs before running the full client.

```bash
python -m src.secure_inference.serialization_test
python -m src.secure_inference.serialization_process_test
```

The client evaluates the entire input file in one process. The memory benchmark repeats the computation and writes raw readings to `memory_usage.csv`. Step D automatically updates `memory_usage_summary.csv` with the count, mean, minimum and maximum for each stage.

```bash
python -m src.secure_inference.client
python -m src.secure_inference.memory_usage
python -m src.secure_inference.plaintext_performance
exit
```

### D. Compare the new logits and refresh the figures on the host

Use the lightweight comparison environment. If you already set it up in Section 10, start with the `source` command and skip the install.

```bash
python3.12 -m venv .venv-compare
source .venv-compare/bin/activate
python -m pip install -r requirements.txt
python src/plaintext/compare_secure_results.py --require-all --plots
python src/plaintext/make_module6_figures.py
deactivate
```

## 12. Work Completed So Far

We have completed the main implementation and evaluation work across Modules 1–6.

### Module 1 – Research Paper and Project Understanding

Completed:

- Studied the NEXUS research paper.
- Identified the problem of privacy-preserving Transformer inference.
- Defined the project scope and research questions.
- Studied how Homomorphic Encryption can be applied to selected Transformer operations.

### Module 2 – Environment and Security Foundations

Completed:

- Created the GitHub repository.
- Installed and configured Docker.
- Set up Ubuntu 24.04 inside Docker.
- Configured an x86-64 container using platform emulation.
- Installed Python dependencies and OpenFHE.
- Studied CKKS, IND-CPA, RLWE-related assumptions, and the semi-honest server threat model.

### Module 3 – Plaintext Transformer Classifier

Completed:

- Prepared the DistilBERT SST-2 classifier-head dataset.
- Generated plaintext logits and predictions.
- Established the plaintext accuracy baseline.
- Prepared the classifier-head data for encrypted inference.

Dataset details:

| Data | Shape |
|---|---:|
| Input features (X) | 872 × 768 |
| Weight matrix (W) | 768 × 2 |
| Bias (b) | 2 |
| Plaintext logits | 872 × 2 |
| Labels | 872 |

Plaintext accuracy:

**91.06%**

### Module 4 – CKKS Parameter Evaluation

Completed:

- Created the CKKS encryption context using OpenFHE.
- Evaluated ring dimension and security settings.
- Tested different scaling sizes.
- Compared numerical error and computation time.
- Tested matrix computation with different matrix sizes.

Important configuration:

| Parameter | Setting |
|---|---|
| Ring Dimension | 16,384 |
| Security Level | HEStd_128_classic |
| Multiplicative Depth | 2 |
| Scaling Sizes Tested | 40, 50, 55 |

Numerical error results from the scaling-size comparison:

| Scaling Size | Mean Absolute Error |
|---|---:|
| 40 | 3.10 × 10⁻⁸ |
| 50 | 2.37 × 10⁻¹¹ |
| 55 | 9.61 × 10⁻¹³ |

Scaling size 55 produced the smallest numerical error in this experiment.

We also compared 4 × 4 and 8 × 8 matrix experiments. The larger matrix required considerably more computation time.

Detailed results are available in:

`docs/module-4-results.md`

### Module 5 – Secure Inference Implementation

Completed:

- Implemented client-side CKKS encryption.
- Implemented server-side encrypted computation.
- Implemented encrypted input and output serialization.
- Tested a separate server process.
- Implemented client-side decryption.
- Compared decrypted logits against plaintext logits.
- Measured ciphertext sizes and inference performance.

The implementation uses CKKS with a ring dimension of 16,384 and 1,024 slots.

The 872-sample evaluation in `client.py` calls the server function inside the client process. We tested a separate server process on sample 0 only.

#### Module 5 Results

| Metric | Result |
|---|---:|
| Number of Samples | 872 |
| Plaintext Accuracy | 91.06% |
| Decrypted Accuracy | 91.06% |
| Prediction Agreement | 100% |
| Mean Absolute Error | 1.84 × 10⁻¹² |
| Maximum Absolute Error | 8.27 × 10⁻¹² |
| RMSE | 2.31 × 10⁻¹² |
| Total Inference Time | 908.145 seconds |

All 872 predictions matched between plaintext and decrypted encrypted computation.

#### Serialization Results

| Serialized Item | Size |
|---|---:|
| Context | 677 bytes |
| Input Ciphertext | 1,049,681 bytes |
| Evaluation Sum Keys | 40,907,967 bytes |

The serialization and separate server-process tests completed successfully.

Detailed results are available in:

`docs/module-5-evaluation.md`

### Module 6 – Accuracy, Performance, and Resource Evaluation

Completed:

- Measured memory usage at different inference stages.
- Measured plaintext performance.
- Compared plaintext and encrypted computation.
- Evaluated different CKKS scaling parameters.
- Compared matrix computation sizes.
- Generated performance and memory visualizations.
- Prepared a Module 6 summary table and experiment results.

#### 12.1 Encrypted Inference Performance

Average time measurements:

| Operation | Average Time |
|---|---:|
| Context Creation | 0.0836 seconds |
| Key Generation | 0.4393 seconds |
| Encryption | 0.0637 seconds per sample |
| Server Computation | 0.8405 seconds per sample |
| Decryption | 0.1177 seconds per sample |
| Total | 1.0218 seconds per sample |

The server computation was the largest part of the measured per-sample encrypted inference time.

#### 12.2 Memory Usage

Average memory measurements:

| Stage | Average Memory |
|---|---:|
| Initial | 108.46 MB |
| After Context Creation | 114.71 MB |
| After Key Generation | 193.07 MB |
| After Encryption | 198.28 MB |
| After Server Computation | 198.14 MB |
| After Decryption | 198.31 MB |

Peak recorded memory usage:

**200.30 MB**

Memory increase over the initial measurement:

**91.84 MB**

#### 12.3 Plaintext Performance

The plaintext classifier-head benchmark used:

- 872 samples.
- 100 runs.
- Average time for all samples: 0.01878 seconds.
- Average time per sample: approximately 0.00002154 seconds.

The plaintext benchmark is much faster than the encrypted classifier-head computation.

These measurements are specific to our experiment and environment. Different benchmark scopes should not be treated as identical comparisons.

#### 12.4 Parameter Comparison

We evaluated different scaling sizes and matrix sizes.

| Experiment | Computation Time (seconds) | Mean Absolute Error |
|---|---:|---:|
| Scaling Size 40 | 2.6703 | 3.10 × 10⁻⁸ |
| Scaling Size 50 | 2.7699 | 2.37 × 10⁻¹¹ |
| Scaling Size 55 | 2.6380 | 9.61 × 10⁻¹³ |

Matrix computation comparison:

| Matrix Size | Computation Time (seconds) |
|---|---:|
| 4 × 4 | 2.6206 |
| 8 × 8 | 29.0476 |

These results show that encryption parameters and computation size affect both numerical accuracy and performance.

#### 12.5 Module 6 Output Files

The generated results are stored in:

`experiments/module_6_evaluation/`

Important files include:

- `memory_usage.csv`
- `memory_usage_summary.csv`
- `plaintext_performance.csv`
- `parameter_comparison.csv`
- `module6_summary_table.csv`

Generated figures are stored in:

`experiments/module_6_evaluation/figures/`

Detailed results are available in:

`docs/module-6-evaluation.md`

## 13. Current Project Status

| Component | Status |
|---|---|
| NEXUS research and project understanding | Completed |
| Environment and Docker setup | Completed |
| OpenFHE installation | Completed |
| Cryptography and threat-model study | Completed |
| Plaintext DistilBERT classifier baseline | Completed |
| SST-2 dataset preparation | Completed |
| CKKS parameter experiments | Completed |
| CKKS scalar, vector, and matrix experiments | Completed |
| Client-side encryption | Completed |
| Server-side encrypted computation | Completed |
| Encrypted input/output serialization | Completed |
| Client-side decryption | Completed |
| Plaintext and encrypted comparison | Completed |
| Accuracy evaluation | Completed |
| Performance evaluation | Completed |
| Memory usage evaluation | Completed |
| Parameter comparison | Completed |
| Module 6 documentation and figures | Completed |
| Final presentation recording | Completed |

## 14. Security Scope and Limitations

Our security model assumes an **honest-but-curious server**.

This means the server follows the protocol but may try to learn information from the data it receives.

Our main security objective is to protect the client's input during server-side computation.

The implementation focuses on:

- Keeping the secret key with the client.
- Sending encrypted input to the server.
- Performing supported computations on ciphertext.
- Returning encrypted output.
- Decrypting the output only on the client side.
- Understanding the relevant CKKS security assumptions.

There are also limitations:

1. Homomorphic Encryption does not automatically hide metadata such as ciphertext sizes, request timing, or communication patterns.
2. CKKS introduces approximate numerical errors.
3. A standard Transformer cannot run unchanged on CKKS ciphertext.
4. Homomorphic Encryption alone does not guarantee that the server performs computations correctly.
5. Our prototype does not implement verifiable computation or malicious-server integrity protection.
6. Our experiments do not independently prove the security of CKKS.
7. Our encrypted inference evaluation focuses on the classifier head, not the complete DistilBERT model.

These limitations are important when interpreting our experimental results.

## 15. Team Contributions
The project was completed by Dhruv kalra and Khushboo Pandey, with both of us contributing to different parts of the work.

### Khushboo Pandey

- Set up Docker and the OpenFHE environment.
- Worked on CKKS encryption and encrypted inference.
- Ran experiments with different CKKS parameters and matrix sizes.
- Built the client-server workflow and worked on ciphertext serialization.
- Tested communication between separate client and server processes.
- Worked on Module 6 experiments for memory usage, plaintext performance, and parameter comparison.
- Helped organize the results and prepare the presentation.

### Dhruv

- Reviewed the NEXUS paper and worked on the project scope and threat model.
- Built the plaintext DistilBERT baseline using the SST-2 dataset.
- Prepared the classifier features, weights, bias, and plaintext results.
- Compared the plaintext results with the decrypted encrypted results.
- Worked on the Module 5 and Module 6 evaluation.
- Prepared figures, summary tables, and project documentation.

### Shared Work

- Planned the project and discussed the research approach.
- Worked together on integration and testing.
- Reviewed the accuracy, security, and performance results.
- Contributed to the final report and presentation.

| Module | Work |
|---|---|
| Module 1 | Research paper analysis and project understanding |
| Module 2 | Environment setup and cryptography foundations |
| Module 3 | Plaintext DistilBERT and SST-2 baseline |
| Module 4 | CKKS and OpenFHE experiments |
| Module 5 | Client-server encrypted inference prototype |
| Module 6 | Accuracy, performance, and memory evaluation |

### Shared Responsibilities

- Research and project planning.
- Client-server integration.
- CKKS implementation and testing.
- Accuracy and performance comparisons.
- Security analysis.
- Documentation and presentation.

## 16. Conclusion

Through this project, we studied how Homomorphic Encryption can help protect user data during selected AI inference computations.

We successfully built a local CKKS prototype using OpenFHE, prepared a plaintext DistilBERT classifier-head baseline, implemented encrypted classifier-head inference, and evaluated its accuracy, performance, and memory usage.

Our Module 5 experiment achieved 100% prediction agreement between plaintext and decrypted encrypted results across 872 samples.

Our Module 6 evaluation showed the additional time and memory required by encrypted computation compared with plaintext computation.

The results help us understand the practical trade-offs involved in applying Homomorphic Encryption to Transformer-related inference.

Our project focuses on three main areas:

**Accuracy – Security – Performance**

## 17. Repository

GitHub:

https://github.com/khushboopandey6/secure-transformer-inference-tradeoffs
