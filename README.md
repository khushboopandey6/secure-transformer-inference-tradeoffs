# Evaluating the Accuracy–Security–Performance Trade-offs in Non-Interactive Secure Transformer Inference

## 1. About the Project

This project explores how we can use **Homomorphic Encryption (HE)** to protect user data while performing selected Transformer-related computations.

Normally, when we send text to an AI model hosted on a server, the server receives our input in plaintext. This can create privacy concerns, especially when the input contains personal or sensitive information.

Homomorphic Encryption allows certain mathematical operations to be performed directly on encrypted data. This means the server can process encrypted numerical values without directly seeing the original input.

In this project, we are using **CKKS Homomorphic Encryption with OpenFHE** to build a small experimental prototype.

We are also using **DistilBERT and the SST-2 sentiment classification dataset** for our planned plaintext AI/ML baseline.

Our main goal is to understand the trade-offs between accuracy, security, and performance when using encrypted computation for Transformer-related operations.

> We are not planning to reproduce the complete NEXUS system. Our focus is to implement and evaluate a manageable part of the problem.

## Project Presentation

**Final Project Video (10 minutes):** [Watch Presentation](PASTE_GOOGLE_DRIVE_LINK_HERE)

---

## 2. Research Questions

Our project focuses on three main research questions.

### RQ1: Accuracy

How does CKKS-based encrypted computation affect the numerical accuracy and prediction quality of selected Transformer-related operations compared with plaintext computation?

We will compare plaintext results with decrypted encrypted results and measure numerical approximation error.

### RQ2: Performance

What computational and resource overhead does Homomorphic Encryption introduce when performing selected Transformer-related operations?

We will measure:

- Key generation time.
- Encryption time.
- Encrypted computation time.
- Decryption time.
- Ciphertext size and memory usage, where possible.

### RQ3: Security and Privacy

What privacy guarantees does our client-server CKKS workflow provide, and what information may still be exposed to an honest-but-curious server?

We will study:

- Client-side encryption.
- Secret-key protection.
- Server-side encrypted computation.
- IND-CPA confidentiality.
- CKKS security assumptions.
- Possible metadata leakage.
- Limitations of Homomorphic Encryption.

---

## 3. Related Research: NEXUS

Our project is inspired by the research paper:

**NEXUS: Secure Transformer Inference Made Non-interactive.**

NEXUS explores privacy-preserving Transformer inference using Homomorphic Encryption.

We are studying this paper to understand how encrypted computation can be used in Transformer models.

However, our implementation has a smaller scope.

### What We Are Doing Differently

Our focus is on:

1. Building a small CKKS prototype using OpenFHE.
2. Experimenting with encrypted scalar, vector, and matrix operations.
3. Measuring numerical approximation error.
4. Measuring encryption, computation, and decryption overhead.
5. Studying the security assumptions and threat model.
6. Exploring selected Transformer-related operations.
7. Comparing plaintext and encrypted computation.

We are not implementing a new encryption scheme or claiming to reproduce the complete NEXUS system.

---

## 4. Connection to Our Cryptography Course

We also want to connect our implementation with the provable security concepts covered in our cryptography course.

The main concepts relevant to our project are:

- **Computational Security:** Understanding why an attacker should not be able to recover the original plaintext using realistic computational resources.
- **Security Reductions and Hardness Assumptions:** Understanding how cryptographic security relates to underlying mathematical problems.
- **IND-CPA Confidentiality:** Understanding the confidentiality objective of encryption against chosen-plaintext attacks.
- **Homomorphic Encryption:** Understanding how computations can be performed on encrypted values.
- **Correctness:** Checking whether decrypting an encrypted computation produces a result close to the expected plaintext result.

CKKS relies on lattice-related cryptographic constructions and RLWE-related hardness assumptions. We will use relevant research literature to understand these assumptions.

Our experiments demonstrate functionality, numerical accuracy, and performance. They do not independently prove the cryptographic security of CKKS.

---

## 5. Proposed Architecture

We are following a local-first client-server architecture.

The client encrypts the input, the server performs selected encrypted computations, and the client decrypts the returned result.

```text
                  CLIENT
        ---------------------------
        1. User provides text
        2. Tokenization / Encoding
        3. Generate CKKS keys
        4. Encrypt numerical input
        5. Keep secret key locally
        ---------------------------
                    |
                    |
             Encrypted Input
                    |
                    v
                  SERVER
        ---------------------------
        6. Receive ciphertext
        7. Receive required public
           and evaluation keys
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

### Important Security Point

The secret key stays with the client.

The server receives ciphertext and the public/evaluation material required for computation. It should never receive the client's secret key.

The server returns encrypted output, and only the client decrypts that output.

---

## 6. AI/ML Component

We plan to use:

| Component | Technology |
|---|---|
| Transformer Model | DistilBERT |
| Dataset | SST-2 |
| Task | Sentiment Classification |
| Plaintext Baseline | DistilBERT |
| Encrypted Computation | CKKS |
| HE Library | OpenFHE |

A standard DistilBERT model cannot simply run unchanged on CKKS ciphertext.

Transformer models contain operations such as:

- Matrix multiplication.
- Attention.
- Softmax.
- GELU.
- Layer Normalization.

Some of these operations require special approximations and additional Homomorphic Encryption techniques.

Therefore, our initial focus is on selected Transformer-related operations, especially linear computation:

```text
Y = XW + b
```

We will first establish the plaintext baseline and then investigate the encrypted version of the selected operation.

We will not claim that complete DistilBERT inference is running on encrypted data unless we successfully implement and evaluate it.

---

## 7. Tools and Technologies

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
| Version Control | Git and GitHub |
| Experiment Results | CSV |
| Documentation | Markdown |
| Development Environment | Local MacBook Air |

### Why Are We Using Docker?

Our development machine is a MacBook Air with Apple Silicon (`arm64`).

We initially faced an issue installing the OpenFHE Python package in the ARM64 environment.

To resolve this, we used an x86-64 Docker container with platform emulation.

Docker gives us a consistent Linux environment to install and run OpenFHE.

We are currently following a **local-first approach**, so we are not using AWS EC2 for the initial prototype.

Cloud deployment can be considered as future work.

---

## 8. Project Structure

Our planned project structure is:

```text
secure-transformer-inference-tradeoffs/
│
├── README.md
├── PROJECT_PLAN.md
│
├── docs/
│   ├── paper-notes.md
│   ├── threat-model.md
│   ├── protocol-design.md
│   ├── security-analysis.md
│   ├── ckks-experiment-notes.md
│   ├── ckks-vector-experiment.md
│   ├── ckks-matrix-experiment.md
│   └── ckks-matrix-performance.md
│
├── configs/
│   └── ckks/
│
├── data/
│   └── README.md
│
├── src/
│   ├── plaintext/
│   │   ├── load_dataset.py
│   │   ├── distilbert_baseline.py
│   │   └── linear_layer.py
│   │
│   ├── he/
│   │   ├── ckks_demo.py
│   │   ├── ckks_multiplication.py
│   │   ├── ckks_performance.py
│   │   ├── ckks_vector.py
│   │   ├── ckks_matrix.py
│   │   └── ckks_matrix_performance.py
│   │
│   ├── client/
│   │
│   ├── server/
│   │
│   └── evaluation/
│
├── experiments/
│   ├── ai_results/
│   └── he_results/
│
├── results/
│   ├── raw/
│   └── figures/
│
├── tests/
│
└── report/
    └── final-report.md
```

Some directories and files are planned for upcoming implementation and may not exist yet.

---

## 9. Work Completed So Far

We have completed the initial environment setup and several CKKS experiments.

### 9.1 Environment Setup

Completed:

- Created the GitHub repository.
- Installed Docker.
- Set up Ubuntu 24.04 inside Docker.
- Configured an x86-64 container using platform emulation.
- Installed Python dependencies.
- Created a Python virtual environment.
- Installed OpenFHE.
- Verified that OpenFHE imports successfully.

Environment details:

```text
Python: 3.12.3
OpenFHE: 1.5.1.0.24.4
Docker: 29.10.1
Container OS: Ubuntu 24.04
Architecture: x86-64 emulation
```

### 9.2 CKKS Addition

File:

```text
src/he/ckks_demo.py
```

Experiment:

```text
Encrypted 5 + Encrypted 3

Decrypted result ≈ 8
```

Status: Completed successfully.

### 9.3 CKKS Multiplication

File:

```text
src/he/ckks_multiplication.py
```

Experiment:

```text
Encrypted 5 × Encrypted 3

Decrypted result ≈ 15
```

Status: Completed successfully.

### 9.4 CKKS Performance Experiment

File:

```text
src/he/ckks_performance.py
```

We performed 10 runs of encrypted scalar multiplication.

Average results:

| Operation | Average Time |
|---|---:|
| Encryption | 64.5475 ms |
| Encrypted Computation | 41.7921 ms |
| Decryption | 47.0222 ms |

Numerical error:

```text
Approximately 1.18 × 10^-11
```

Results are saved in:

```text
experiments/he_results/ckks_results.csv
```

### 9.5 CKKS Vector Operations

File:

```text
src/he/ckks_vector.py
```

Input:

```python
A = [1, 2, 3, 4]
B = [5, 6, 7, 8]
```

Encrypted addition:

```text
[6, 8, 10, 12]
```

Encrypted element-wise multiplication:

```text
[5, 12, 21, 32]
```

Status: Completed successfully.

### 9.6 CKKS Matrix Multiplication

File:

```text
src/he/ckks_matrix.py
```

Input matrices:

```python
A = [
    [1, 2],
    [3, 4]
]

B = [
    [5, 6],
    [7, 8]
]
```

Expected plaintext result:

```text
[
    [19, 22],
    [43, 50]
]
```

Decrypted encrypted result:

```text
[
    [19, 22],
    [43, 50]
]
```

Status: Completed successfully.

Note: This is a simple scalar-per-element implementation, not an optimized packed CKKS matrix multiplication implementation.

### 9.7 CKKS Matrix Performance Experiment

File:

```text
src/he/ckks_matrix_performance.py
```

We compared a small plaintext matrix multiplication with its encrypted implementation.

Measured results:

| Operation | Time |
|---|---:|
| Plaintext Matrix Computation | 0.19071 ms |
| Key Generation | 116.19600 ms |
| Encryption | 350.52317 ms |
| Encrypted Computation | 315.65225 ms |
| Decryption | 193.95475 ms |

Average numerical error:

```text
1.578293051807 × 10^-11
```

Results are saved in:

```text
experiments/he_results/ckks_matrix_performance.csv
```

This is a preliminary single-run experiment. We need more runs and larger inputs before making general performance conclusions.

---

## 10. Current Project Status

The project is currently in the prototype and experimental implementation stage.

| Component | Status |
|---|---|
| GitHub repository setup | Completed |
| Docker environment setup | Completed |
| OpenFHE installation | Completed |
| CKKS addition | Completed |
| CKKS multiplication | Completed |
| CKKS scalar performance experiment | Completed |
| CKKS vector operations | Completed |
| CKKS matrix multiplication | Completed |
| CKKS matrix performance experiment | Completed |
| NEXUS paper analysis | In Progress |
| Threat model documentation | In Progress |
| Plaintext DistilBERT baseline | Pending |
| SST-2 dataset evaluation | Pending |
| Selected Transformer linear operation | Pending |
| Client-side encryption workflow | Pending |
| Server-side encrypted computation | Pending |
| Encrypted output return | Pending |
| Client-side decryption workflow | Pending |
| Security analysis | In Progress |
| Accuracy and performance comparison | Pending |
| Final report | Pending |
| Final presentation | Pending |

---

## 11. Team Responsibilities

We have divided the project into modules.

| Module | Work | Responsible |
|---|---|---|
| Module 1 | NEXUS paper analysis and security understanding | Dhruv |
| Module 2 | GitHub, Docker, Python, and OpenFHE setup | Khushboo |
| Module 3 | Plaintext DistilBERT and SST-2 baseline | Dhruv |
| Module 4 | CKKS and OpenFHE experiments | Khushboo |
| Module 5 | Client-server encrypted inference prototype | Both |
| Module 6 | Accuracy, performance, and security evaluation | Both |
| Module 7 | Documentation, report, and presentation | Both |

### Khushboo's Responsibilities

- Development environment setup.
- Docker configuration.
- OpenFHE installation.
- CKKS scalar experiments.
- CKKS vector experiments.
- CKKS matrix experiments.
- Performance measurements.
- Client-side encryption implementation.
- Contribution to security and evaluation.

### Dhruv's Responsibilities

- NEXUS research paper analysis.
- Threat model and security research.
- Plaintext DistilBERT baseline.
- SST-2 dataset evaluation.
- Plaintext prediction and performance measurements.
- Contribution to secure inference and evaluation.

### Shared Responsibilities

- Client-server integration.
- Selected encrypted Transformer operation.
- Accuracy comparison.
- Security analysis.
- Final report and presentation.

---

## 12. Security Scope and Limitations

Our initial security model assumes an **honest-but-curious server**.

This means the server follows the protocol but may try to learn information from the data it receives.

Our main security objective is to protect the client's input during server-side computation.

We will focus on:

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
5. Our initial prototype does not implement verifiable computation or malicious-server integrity protection.
6. Our project does not independently prove the security of CKKS.

We will explain these limitations in our final security analysis.

---

## 13. Next Steps

Our next implementation steps are:

1. Complete the NEXUS paper analysis and threat model.
2. Set up DistilBERT and the SST-2 dataset.
3. Run the plaintext sentiment classification baseline.
4. Record plaintext predictions, accuracy, and inference time.
5. Select a suitable Transformer-related linear operation.
6. Implement the selected operation in plaintext.
7. Implement client-side CKKS encryption.
8. Implement server-side encrypted computation.
9. Return encrypted output to the client.
10. Decrypt the output on the client side.
11. Compare plaintext and encrypted results.
12. Measure numerical error and performance overhead.
13. Complete the security analysis.
14. Prepare the final report and presentation.

---

## 14. Expected Final Results

At the end of the project, we aim to have:

- A working local-first CKKS prototype using OpenFHE.
- Encrypted scalar, vector, and matrix operation experiments.
- A plaintext DistilBERT baseline using SST-2.
- Selected Transformer-related encrypted computation.
- A client-server workflow that keeps the secret key on the client.
- Encrypted output returned to the client.
- Numerical accuracy comparisons.
- Performance measurements.
- A security analysis connected to provable security concepts.
- A final research report and recorded presentation.

Our final evaluation will focus on the three main research questions: accuracy, security, and performance.

---

## 15. Final Presentation

The instructor requested an approximately 10-minute recorded presentation.

We plan to cover:

1. Project topic and motivation.
2. NEXUS research paper and related work.
3. CKKS and Homomorphic Encryption.
4. Provable security concepts from the course.
5. Client-server architecture.
6. Implementation and experiments.
7. Accuracy and performance results.
8. Challenges and solutions.
9. Security limitations.
10. Conclusion and future work.

**Presentation recording:** To be added after completion.

---

## 16. Detailed Project Plan

For the complete project plan, module descriptions, implementation details, experiment status, security discussion, and presentation requirements, see:

[`PROJECT_PLAN.md`](PROJECT_PLAN.md)

---

## 17. Conclusion

Through this project, we want to understand how Homomorphic Encryption can help protect user data during AI inference.

So far, we have set up our local development environment and successfully tested CKKS addition, multiplication, vector operations, matrix multiplication, and preliminary performance measurements using OpenFHE.

Our next step is to connect these experiments with selected Transformer-related computations and develop the client-server encrypted inference workflow.

We want to understand not only whether encrypted computation works, but also how much accuracy and performance overhead it introduces and what privacy guarantees it provides.

The main focus of our project remains:

**Accuracy – Security – Performance**

---
