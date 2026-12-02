
# Evaluating the Accuracy–Security–Performance Trade-offs in Non-Interactive Secure Transformer Inference

<!-- Add your Google Drive presentation link here when the video is ready -->

**Project Type:** Cryptography, Privacy-Preserving AI, and Machine Learning

**Implementation Scope:** Local-first prototype

**Main Technology:** Python, OpenFHE, CKKS, Docker, PyTorch, and DistilBERT

---

## 1. Project Overview

This project explores privacy-preserving Transformer inference using Homomorphic Encryption (HE), with a focus on the CKKS encryption scheme.

The main idea is to allow a client to send encrypted numerical data to a server, let the server perform selected computations without decrypting the data, and return an encrypted result to the client.

The client keeps the secret key and decrypts the result locally.

Our project is inspired by the research paper **NEXUS: Secure Transformer Inference Made Non-interactive**.

However, we are not trying to reproduce the complete NEXUS system. Our focus is to implement and evaluate a manageable part of the problem.

We are building a smaller prototype using OpenFHE and CKKS and studying the accuracy, performance overhead, and privacy properties of selected encrypted computations.

We also plan to connect the cryptography implementation with an AI/ML task using DistilBERT and the SST-2 sentiment classification dataset.

---

## 2. Project Objectives

The main objectives of this project are:

- Understand non-interactive secure Transformer inference.
- Study Homomorphic Encryption and the CKKS scheme.
- Implement encrypted arithmetic using OpenFHE.
- Explore encrypted vector and matrix operations.
- Build a plaintext Transformer baseline using DistilBERT.
- Use SST-2 for sentiment classification.
- Implement selected Transformer-related computations using CKKS.
- Design a client-server workflow where the server processes encrypted data.
- Compare plaintext and encrypted computation results.
- Evaluate accuracy, performance, and security/privacy limitations.

---

## 3. Research Questions

Our project focuses on three main research questions.

### RQ1: Accuracy

**How does CKKS-based encrypted computation affect the numerical accuracy and prediction quality of selected Transformer-related operations compared with their plaintext equivalents?**

We will investigate:

- Differences between plaintext and decrypted CKKS results.
- Numerical approximation error.
- Effects of CKKS parameters on precision.
- Prediction agreement and classification accuracy, where the encrypted prototype supports a complete prediction path.

Measurements:

- Plaintext output.
- Decrypted CKKS output.
- Absolute and relative numerical error.
- Prediction agreement.
- Classification accuracy, where applicable.

### RQ2: Performance

**What computational and resource overhead does Homomorphic Encryption introduce when performing selected Transformer-related operations?**

We will measure:

- Key generation time.
- Encryption time.
- Homomorphic computation time.
- Decryption time.
- Plaintext versus encrypted execution time.
- Ciphertext size.
- Memory usage, where practical.
- Effects of different CKKS configurations and input sizes.

### RQ3: Security and Privacy

**What privacy guarantees does our client-server CKKS workflow provide, and what information may still be exposed to an honest-but-curious server?**

We will investigate:

- Protection of original user input.
- Protection of encrypted output.
- Client-side secret-key management.
- Information visible to the server.
- CKKS security assumptions.
- Metadata leakage.
- Limitations of Homomorphic Encryption.

The client keeps the secret key. The server receives encrypted data and the required public/evaluation keys but should never receive the secret key.

**Important:** CKKS protects supported computations under its security assumptions. It does not automatically guarantee correct server computation or eliminate all metadata leakage.

---

## 4. How Our Project Differs from NEXUS

Our project is based on the ideas presented in NEXUS, but we are not reproducing the complete system.

| Area | NEXUS | Our Project |
|---|---|---|
| Main goal | Non-interactive secure Transformer inference | Evaluate accuracy, performance, and privacy trade-offs |
| Implementation | Complete research system with specialized optimizations | Smaller prototype using OpenFHE and CKKS |
| Encrypted computation | Transformer inference with specialized handling | Basic arithmetic, vectors, matrices, and selected Transformer-related operations |
| AI component | Research system's Transformer implementation | DistilBERT and SST-2 plaintext baseline |
| Performance | System-level evaluation | Measure individual encryption, computation, and decryption costs |
| Security | NEXUS protocol and security design | Analyze our prototype's threat model and privacy limitations |
| Environment | Research system environment | Local-first Docker environment |

Our contribution is a controlled implementation and experimental evaluation of selected encrypted computations.

We do not claim to introduce a new Homomorphic Encryption algorithm or reproduce the complete NEXUS system.

---

## 5. System Architecture

Our proposed system follows a client-server architecture.

Initially, both client and server will run locally on our MacBook using Docker.

### Architecture

```text
                 CLIENT
              (MacBook)
                   |
                   v
          User enters input text
                   |
                   v
          Tokenization / Encoding
                   |
                   v
           CKKS Key Generation
                   |
                   v
          Encrypt Numerical Input
                   |
                   v
         Encrypted Input + Keys
                   |
                   v
        -------------------------
        |       SERVER          |
        |    Docker Container   |
        |                       |
        | Receive Ciphertext    |
        |                       |
        | Perform Selected      |
        | Encrypted Computation |
        |                       |
        | No Secret Key         |
        |                       |
        -------------------------
                   |
                   v
            Encrypted Output
                   |
                   v
                 CLIENT
                   |
                   v
            Decrypt Result
                   |
                   v
          Compare with Plaintext
              AI Baseline
```

### Client Responsibilities

- Accept user input.
- Convert input into numerical representations.
- Generate CKKS keys.
- Keep the secret key locally.
- Encrypt the input.
- Send ciphertext and required evaluation material.
- Receive encrypted output.
- Decrypt the result.

### Server Responsibilities

- Receive encrypted input.
- Receive required public/evaluation keys.
- Perform selected homomorphic computations.
- Avoid decrypting the original input.
- Return encrypted output.

**Note:** This is our intended architecture. The complete client-server integration is still under development.

---

## 6. AI/ML Component

We plan to use DistilBERT for sentiment classification.

### Model

- DistilBERT
- PyTorch
- Hugging Face Transformers

### Dataset: SST-2

SST-2 (Stanford Sentiment Treebank) is a public dataset containing movie-review sentences labeled as positive or negative.

Dataset source:

https://huggingface.co/datasets/nyu-mll/glue

Configuration: `sst2`

Dataset splits:

| Split | Number of examples |
|---|---:|
| Training | 67,349 |
| Validation | 872 |
| Test | 1,821 |

The standard test split does not provide publicly usable labels for ordinary accuracy evaluation. We plan to use the validation split for labeled accuracy measurements.

### Example

Input:

```text
I really enjoyed this movie.
```

Expected sentiment:

```text
Positive
```

Another example:

```text
This movie was terrible.
```

Expected sentiment:

```text
Negative
```

### Downloading the Dataset

We use Hugging Face Datasets to download SST-2 directly.

Install dependencies:

```bash
pip install datasets transformers torch
```

Create:

```text
src/plaintext/load_dataset.py
```

Example:

```python
from datasets import load_dataset

# Download SST-2
dataset = load_dataset("nyu-mll/glue", "sst2")

# Print dataset information
print(dataset)

# Display a training example
print(dataset["train"][0])

# Display dataset sizes
print("Training:", len(dataset["train"]))
print("Validation:", len(dataset["validation"]))
print("Test:", len(dataset["test"]))
```

Run:

```bash
python src/plaintext/load_dataset.py
```

The dataset is downloaded and cached by Hugging Face.

We do not need to upload the entire dataset to GitHub.

### Plaintext Baseline

We will first implement normal DistilBERT inference without encryption.

The baseline will provide:

- Sentiment predictions.
- Classification accuracy on the validation split.
- Inference time.
- Model resource usage, where practical.

### Encrypted Prototype

After establishing the plaintext baseline, we will investigate selected Transformer-related computations using CKKS.

We will not assume that standard DistilBERT can run unchanged over encrypted data.

Our initial goal is to implement a manageable encrypted operation, such as a small linear layer:

```text
Y = XW + b
```

We will compare plaintext and decrypted CKKS results.

A complete encrypted DistilBERT implementation is outside our initial scope.

---

## 7. Implementation and Repository Structure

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
│   ├── server/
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

Some folders and files in this structure are planned and will be added as implementation progresses.

---

## 8. Work Completed So Far

This section describes the actual work completed so far.

### 8.1 Project Setup

- Created the GitHub repository.
- Created the initial project structure.
- Set up Docker.
- Created an Ubuntu 24.04 container.
- Created a Python virtual environment.
- Installed OpenFHE.
- Successfully imported OpenFHE.

### 8.2 CKKS Addition

File:

```text
src/he/ckks_demo.py
```

Implemented:

- Created CKKS context.
- Generated keys.
- Encrypted numerical values.
- Performed encrypted addition.
- Decrypted the result.

Test:

```text
5 + 3 = 8
```

Result: Approximately 8.0.

Status: Completed and tested.

### 8.3 CKKS Multiplication

File:

```text
src/he/ckks_multiplication.py
```

Implemented encrypted multiplication.

Test:

```text
5 × 3 = 15
```

Result: Approximately 15.0.

Status: Completed and tested.

### 8.4 CKKS Performance Experiment

File:

```text
src/he/ckks_performance.py
```

Implemented:

- Repeated encrypted multiplication 10 times.
- Measured encryption time.
- Measured computation time.
- Measured decryption time.
- Calculated numerical approximation error.
- Saved results to CSV.

Results file:

```text
experiments/he_results/ckks_results.csv
```

Initial average measurements:

| Measurement | Average |
|---|---:|
| Encryption | 64.5475 ms |
| Encrypted computation | 41.7921 ms |
| Decryption | 47.0222 ms |
| Numerical error | Approximately 1.18 × 10⁻¹¹ |

Note: These are preliminary measurements from an x86-64 emulated Docker environment on Apple Silicon. Key generation was not included in the per-run measurements.

### 8.5 CKKS Vector Operations

File:

```text
src/he/ckks_vector.py
```

Input vectors:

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

Status: Completed and tested.

### 8.6 CKKS Matrix Multiplication

File:

```text
src/he/ckks_matrix.py
```

Implemented encrypted 2×2 matrix multiplication.

Input:

```text
A = [[1, 2],
     [3, 4]]

B = [[5, 6],
     [7, 8]]
```

Expected result:

```text
[[19, 22],
 [43, 50]]
```

The decrypted result matched the expected plaintext result within a very small numerical error.

This is a small, unoptimized implementation using individually encrypted matrix elements. It is not an optimized packed matrix multiplication implementation.

Status: Completed and tested.

### 8.7 CKKS Matrix Performance

File:

```text
src/he/ckks_matrix_performance.py
```

Results file:

```text
experiments/he_results/ckks_matrix_performance.csv
```

Plaintext result:

```text
[[19.0, 22.0],
 [43.0, 50.0]]
```

Encrypted result:

```text
[[18.999999999994344, 21.999999999985413],
 [43.00000000003186, 50.00000000001103]]
```

Initial measurements:

| Measurement | Time |
|---|---:|
| Plaintext computation | 0.19071 ms |
| Key generation | 116.19600 ms |
| Encryption | 350.52317 ms |
| Encrypted computation | 315.65225 ms |
| Decryption | 193.95475 ms |
| Average numerical error | 1.578293051807 × 10⁻¹¹ |

Note:

- This was a single preliminary run.
- Key generation includes evaluation multiplication key generation.
- Encryption covers eight individually encrypted scalar elements.
- The encrypted computation covers the operations used for the four output elements.
- More repeated experiments and larger inputs are needed.
- The plaintext computation is very small, so these measurements should not be treated as a general performance ratio.

Status: Initial experiment completed; further evaluation pending.

---

## 9. Development Environment

Our development environment is local-first.

We are using a MacBook Air with Apple Silicon architecture.

### Why Docker?

Docker provides a consistent Linux environment for development and testing.

It helps us:

- Isolate dependencies.
- Run Ubuntu.
- Keep the development environment reproducible.
- Avoid installing every Linux dependency directly on macOS.
- Test OpenFHE in a controlled environment.

Docker is not an AWS EC2 instance.

Currently, the implementation is running locally. AWS EC2 may be considered as a future extension.

### Current Environment

| Component | Version / Configuration |
|---|---|
| Host machine | MacBook Air |
| Host architecture | Apple Silicon (ARM64) |
| Container OS | Ubuntu 24.04 |
| Container platform | linux/amd64 |
| Python | 3.12.3 |
| OpenFHE | 1.5.1.0.24.4 |
| Container tool | Docker |

### Architecture Challenge

The initial ARM64 Docker environment could not import the installed OpenFHE package because its native binary was not compatible with that environment.

To overcome this, we created an x86-64 Docker container using platform emulation.

OpenFHE was successfully installed and imported.

---

## 10. Tools and Technologies

| Category | Technology |
|---|---|
| Programming language | Python |
| Homomorphic Encryption | CKKS |
| HE library | OpenFHE |
| AI/ML framework | PyTorch |
| Transformer model | DistilBERT |
| Model library | Hugging Face Transformers |
| Dataset | SST-2 |
| Development environment | Docker |
| Container OS | Ubuntu 24.04 |
| Version control | Git and GitHub |
| Data analysis | Python, CSV, Matplotlib |
| Future deployment | AWS EC2 (optional) |

---

## 11. Current Project Status

| Task | Status |
|---|---|
| Project topic selection | Completed |
| Research questions | Defined |
| NEXUS paper study | Started |
| GitHub repository | Created |
| Docker setup | Completed |
| Ubuntu environment | Completed |
| OpenFHE installation | Completed |
| CKKS addition | Completed |
| CKKS multiplication | Completed |
| CKKS vector operations | Completed |
| CKKS matrix multiplication | Completed |
| Initial CKKS performance experiments | Completed |
| DistilBERT baseline | Pending / to be confirmed |
| SST-2 dataset loading | Instructions prepared; execution pending |
| Threat model documentation | In progress |
| Client-side key management | Planned |
| Client encryption workflow | Planned |
| Server-side encrypted computation | Planned |
| Encrypted output transfer | Planned |
| Client-side decryption | Planned |
| Encrypted Transformer-related linear layer | Planned |
| Accuracy evaluation | Pending |
| Repeated performance experiments | Pending |
| Security/privacy evaluation | Pending |
| Final report | Pending |
| Presentation video | Pending |

---

## 12. Next Steps

Our next implementation tasks are:

### Step 1: Load SST-2

- Install Hugging Face Datasets.
- Download SST-2.
- Inspect the training and validation splits.
- Prepare the dataset for DistilBERT.

### Step 2: Implement Plaintext DistilBERT

- Load pretrained DistilBERT.
- Run sentiment classification.
- Evaluate validation accuracy.
- Measure inference time.
- Save predictions and results.

### Step 3: Improve CKKS Experiments

- Repeat matrix multiplication experiments.
- Test different input sizes.
- Test different CKKS configurations.
- Measure numerical error and performance.
- Save results to CSV.

### Step 4: Implement an Encrypted Linear Layer

Start with:

```text
Y = XW + b
```

- Implement the plaintext computation.
- Implement corresponding supported CKKS operations.
- Decrypt the encrypted result.
- Compare numerical error.

### Step 5: Build Client-Server Prototype

- Generate keys on the client.
- Keep the secret key private.
- Encrypt input.
- Send ciphertext to the server.
- Perform selected encrypted computation.
- Return encrypted output.
- Decrypt the output on the client.

### Step 6: Complete Evaluation

- Compare plaintext and encrypted results.
- Measure accuracy and numerical error.
- Measure encryption and decryption overhead.
- Measure encrypted computation time.
- Analyze security and privacy limitations.
- Generate graphs and tables.

---

## 13. Security Scope and Limitations

Our initial security scope focuses on protecting user input and prediction output.

The model parameters are not our primary privacy target in the first prototype.

### What We Aim to Protect

- Original user input.
- Encrypted input.
- Encrypted output.
- Client secret key.

### What We Do Not Claim

- Complete protection against all possible attacks.
- Protection of model parameters.
- Protection against a malicious server returning incorrect computations.
- Elimination of metadata leakage.
- A complete production-ready secure Transformer system.
- A formal security proof for our own implementation.

We will document the security assumptions and limitations honestly.

---

## 14. Challenges and Solutions

### Challenge 1: OpenFHE Installation on Apple Silicon

The initial ARM64 Docker environment could not import the installed OpenFHE package because of native binary compatibility.

Solution:

We created an x86-64 Docker container using platform emulation and successfully installed OpenFHE.

### Challenge 2: CKKS Approximation

CKKS performs approximate arithmetic, so decrypted results may not be exactly equal to plaintext results.

Solution:

We implemented addition, multiplication, vector, and matrix experiments and measured numerical approximation errors.

### Challenge 3: Matrix Multiplication

Our initial matrix multiplication implementation did not correctly calculate the dot products.

Solution:

We corrected the implementation by encrypting individual matrix elements and performing the required homomorphic multiplications and additions.

### Challenge 4: Performance Overhead

Encrypted computation requires additional operations compared with plaintext computation.

Solution:

We implemented performance experiments to measure key generation, encryption, computation, and decryption separately.

More repeated experiments are still required.

### Challenge 5: Full Transformer Inference

A complete Transformer includes operations such as attention, Softmax, GELU, and LayerNorm. These are not all straightforward to implement using CKKS.

Solution:

We are focusing on selected Transformer-related operations rather than claiming full encrypted DistilBERT inference.

---

## 15. Expected Final Deliverables

At the end of the project, we aim to deliver:

1. A working local-first CKKS prototype using OpenFHE.
2. Encrypted arithmetic, vector, and matrix experiments.
3. A plaintext DistilBERT sentiment-classification baseline.
4. A selected Transformer-related encrypted computation.
5. A client-server workflow that keeps the secret key on the client.
6. Encrypted output returned to the client.
7. Experimental results comparing plaintext and encrypted computation.
8. Accuracy, performance, and security analysis.
9. Documentation of implementation challenges and limitations.
10. A final research report and approximately 10-minute presentation.

---

## 16. References

- NEXUS: Secure Transformer Inference Made Non-interactive.
- Cheon et al., Homomorphic Encryption for Arithmetic of Approximate Numbers (CKKS), ASIACRYPT 2017.
- Hugging Face SST-2 / GLUE Dataset: https://huggingface.co/datasets/nyu-mll/glue
- Hugging Face Transformers: https://huggingface.co/docs/transformers
- OpenFHE: https://openfhe.org/

---

## 17. Conclusion

This project uses NEXUS as its research foundation but focuses on a smaller and more manageable implementation.

So far, we have set up our local Docker environment, installed OpenFHE, and implemented CKKS addition, multiplication, vector operations, matrix multiplication, and initial performance experiments.

Our next major goal is to connect these cryptographic experiments with the AI component and build a client-server prototype.

Through this project, we aim to understand and evaluate three important aspects of privacy-preserving Transformer-related computation:

- Accuracy
- Performance
- Security and privacy

Our focus is on practical implementation, measurable experimental results, and an honest discussion of the limitations of Homomorphic Encryption.
