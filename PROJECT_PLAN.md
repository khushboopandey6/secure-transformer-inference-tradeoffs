# PROJECT PLAN
# Evaluating the Accuracy–Security–Performance Trade-offs in Non-Interactive Secure Transformer Inference

## 1. Project Overview

This project explores how Homomorphic Encryption (HE), specifically the CKKS scheme, can be used to perform selected Transformer-related computations on encrypted data without revealing the original input to the server.

Normally, when a user sends text to an AI model hosted on a server, the server receives the input in plaintext. This creates privacy concerns because the input may contain sensitive or personal information.

Homomorphic Encryption provides a way to perform certain mathematical operations directly on encrypted numerical data. The server can process encrypted values and return an encrypted result without knowing the original plaintext values.

Our project focuses on understanding and evaluating the trade-offs between:

- **Accuracy:** How closely encrypted computation matches plaintext computation.
- **Security and Privacy:** What information remains protected during encrypted inference and what information may still be exposed.
- **Performance:** How much additional computation time and resource overhead encryption introduces.

We use OpenFHE and the CKKS encryption scheme to build a small experimental prototype.

For the AI/ML component, we plan to use DistilBERT with the SST-2 sentiment classification dataset as our plaintext baseline. We will then investigate how selected Transformer-related operations can be implemented using CKKS.

We are not planning to reproduce the complete NEXUS system. Our focus is to implement and evaluate a manageable part of the problem.

---

## 2. Project Goals

The main goals of this project are:

1. Understand how Homomorphic Encryption works and how it can support privacy-preserving machine learning.
2. Study the NEXUS research paper and identify its architecture, security assumptions, and limitations.
3. Implement basic CKKS encryption and encrypted computation using OpenFHE.
4. Build a plaintext AI/ML baseline using DistilBERT and SST-2.
5. Explore encrypted computation for selected Transformer-related operations, particularly linear operations.
6. Compare plaintext and encrypted computation in terms of numerical accuracy and performance.
7. Analyze the privacy guarantees and limitations of the proposed client-server workflow.
8. Connect the implementation with the provable security concepts covered in our cryptography course.

---

## 3. Research Questions

Our project focuses on three research questions.

### RQ1: Accuracy

How does CKKS-based encrypted computation affect the numerical accuracy and prediction quality of selected Transformer-related operations compared with their plaintext counterparts?

We will investigate:

- Differences between plaintext and decrypted encrypted results.
- Numerical approximation error introduced by CKKS.
- Whether encrypted operations produce sufficiently accurate results for the selected computations.
- Whether numerical errors affect downstream prediction quality.

### RQ2: Performance

What computational and resource overhead does Homomorphic Encryption introduce when performing selected Transformer-related operations?

We will measure:

- Key generation time.
- Encryption time.
- Encrypted computation time.
- Decryption time.
- Ciphertext size and memory requirements, where measurable.
- Performance differences between plaintext and encrypted operations.

### RQ3: Security and Privacy

What privacy guarantees does the proposed client-server CKKS workflow provide, and what information may still be exposed to an honest-but-curious server?

We will investigate:

- How CKKS protects client input data.
- Why the secret key must remain with the client.
- What information the server receives.
- How the workflow relates to computational security and IND-CPA confidentiality.
- Potential metadata leakage.
- Security limitations of the prototype.

---

## 4. Background and Related Work

### 4.1 Homomorphic Encryption

Homomorphic Encryption allows mathematical operations to be performed directly on encrypted data.

In a traditional computation:

```text
Plaintext Input
       |
       v
   Computation
       |
       v
Plaintext Output
```

With Homomorphic Encryption:

```text
Plaintext Input
       |
       v
    Encryption
       |
       v
Encrypted Input
       |
       v
Encrypted Computation
       |
       v
Encrypted Output
       |
       v
   Decryption
       |
       v
Plaintext Result
```

The server processes encrypted data without directly accessing the original input.

### 4.2 CKKS Scheme

We use the CKKS (Cheon-Kim-Kim-Song) scheme.

CKKS is designed for approximate arithmetic over encrypted numerical values.

It supports operations such as:

- Encrypted addition.
- Encrypted multiplication.
- Approximate numerical computation.
- Vector and matrix-related operations, subject to the implementation and available evaluation operations.

Unlike exact integer arithmetic, CKKS introduces small numerical approximation errors.

Therefore, evaluating numerical accuracy is an important part of our project.

### 4.3 NEXUS Research Paper

Our project is inspired by the research paper:

**NEXUS: Secure Transformer Inference Made Non-interactive.**

NEXUS investigates privacy-preserving Transformer inference using Homomorphic Encryption.

It addresses the challenge of performing Transformer inference securely while reducing interaction between the client and server.

Our project studies the same general problem but has a smaller implementation scope.

### 4.4 How Our Project Differs from NEXUS

We are not attempting to reproduce the entire NEXUS architecture.

Our focus is:

1. Implementing a manageable CKKS prototype using OpenFHE.
2. Understanding the client-server encryption workflow.
3. Experimenting with encrypted scalar, vector, and matrix operations.
4. Measuring numerical approximation error.
5. Measuring encryption, computation, and decryption overhead.
6. Connecting the security analysis to concepts from our cryptography course.
7. Investigating selected Transformer-related computations rather than implementing a complete encrypted Transformer.

Our contribution is an experimental evaluation of accuracy, security, and performance using a reproducible local-first prototype.

---

## 5. Connection to Provable Security Concepts

An important part of this project is connecting our implementation to the provable security concepts covered in our cryptography course.

We will focus on the concepts that are relevant to Homomorphic Encryption and our client-server architecture.

### 5.1 Computational Security

Computational security studies whether an attacker with realistic computational resources can break a cryptographic construction.

In our project, the server should not be able to recover the client's original input simply by examining the encrypted data.

Our security discussion will consider the computational assumptions behind CKKS and the difficulty of breaking the underlying cryptographic construction.

### 5.2 Security Reductions and Hardness Assumptions

In provable security, a security reduction connects the security of a cryptographic construction to an underlying computational problem.

Our project will discuss why the security of CKKS depends on mathematical hardness assumptions.

In particular, CKKS is based on lattice-related cryptographic constructions and RLWE-related hardness assumptions.

We will study these assumptions using the relevant CKKS research literature.

We will not claim to independently prove the security of CKKS.

### 5.3 IND-CPA Confidentiality

IND-CPA stands for Indistinguishability under Chosen Plaintext Attack.

It is a standard confidentiality security framework covered in our course.

At a high level, it considers whether an attacker can distinguish encryptions of two selected plaintext messages.

We will use the IND-CPA security framework to explain the confidentiality objective of our encrypted client-server workflow.

Our discussion will focus on:

- Why plaintext inputs should remain confidential.
- Why the server should not possess the secret key.
- How encryption protects the client's numerical input.
- How the security model relates to an honest-but-curious server.

We will rely on the cryptographic literature for the formal security treatment of CKKS rather than claiming that our prototype proves IND-CPA security.

### 5.4 Correctness of Encrypted Computation

Correctness means that decrypting the result of an encrypted computation should produce a result corresponding to the intended plaintext computation.

For CKKS, this correctness is approximate rather than exact.

For example:

```text
Plaintext computation:

5 × 3 = 15

Encrypted computation:

Encrypt(5) × Encrypt(3)

Decrypt(result) ≈ 15
```

The difference between the plaintext result and decrypted encrypted result is the numerical approximation error.

We will measure this error in our experiments.

### 5.5 What We Are Not Covering

Not every cryptographic topic from the course is directly relevant to our project.

We will not force unrelated topics such as AES modes, CBC, CTR, PRFs, PRPs, hashing, or MACs into our implementation unless they become relevant to a specific design decision.

Our main security connection is:

- Computational security.
- Security reductions and hardness assumptions.
- Homomorphic Encryption.
- IND-CPA confidentiality.
- Correctness of encrypted computation.

---

## 6. Proposed Architecture

Our project follows a local-first client-server architecture.

The initial implementation runs locally using Docker. We are not currently deploying the prototype on AWS EC2.

Docker provides a controlled Linux environment for running the Python and OpenFHE dependencies.

### 6.1 Architecture Overview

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
        7. Load CKKS context and
           EvalSum keys by tag
        8. Perform supported
           encrypted computation
        9. Return ciphertext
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
            baseline
        ---------------------------
```

### 6.2 Client Responsibilities

The client is responsible for:

- Accepting the original input.
- Converting the input into numerical values.
- Generating the CKKS key material.
- Encrypting the numerical input.
- Keeping the secret key private.
- Preparing the ciphertext, CKKS context, EvalSum keys, key tag, plaintext weights and bias for the server.
- Receiving the encrypted result.
- Decrypting the result locally.

**Important:** The secret key must never be sent to the server.

### 6.3 Server Responsibilities

The server is responsible for:

- Receiving encrypted numerical input.
- Loading the CKKS context, EvalSum keys, key tag, plaintext weights and bias.
- Performing supported encrypted mathematical operations.
- Returning the encrypted result to the client.

The server should not decrypt the client's input or output.

### 6.4 Output Privacy

The server returns an encrypted output.

The output remains encrypted while it is transferred back to the client.

Only the client decrypts the output using its secret key.

This is an important part of our privacy-preserving workflow.

### 6.5 Local-First Deployment

Our initial implementation uses:

- MacBook Air with Apple Silicon.
- Docker.
- Ubuntu Linux container.
- Python virtual environment.
- OpenFHE.

AWS EC2 is not part of the current implementation.

Cloud deployment may be considered as future work after the local prototype is working.

---

## 7. AI/ML Component

### 7.1 Model

We plan to use DistilBERT as the Transformer model for our plaintext baseline.

DistilBERT is a smaller Transformer model designed to retain much of BERT's language understanding capability while reducing model size and computational requirements.

### 7.2 Dataset

We plan to use the SST-2 sentiment classification dataset.

The dataset contains text examples labeled as:

- Positive sentiment.
- Negative sentiment.

### 7.3 Plaintext Baseline

The plaintext baseline will help us understand how the selected AI operations behave without encryption.

We plan to measure:

- Model predictions.
- Baseline accuracy.
- Inference time.
- Numerical outputs for selected operations.

### 7.4 Selected Encrypted Transformer Operations

Running a standard DistilBERT model directly on CKKS ciphertext is not straightforward.

Transformer architectures contain operations such as:

- Matrix multiplication.
- Attention.
- Softmax.
- GELU.
- Layer Normalization.

Some of these operations require specialized approximations and additional Homomorphic Encryption techniques.

Our initial implementation will focus on selected operations that are manageable using CKKS.

The primary starting point is a linear operation:

```text
Y = XW + b
```

Where:

- X = Input vector or matrix.
- W = Weight matrix.
- b = Bias.
- Y = Output.

We will investigate how this operation can be performed on encrypted numerical values and compare the result with plaintext computation.

We will not claim that the complete DistilBERT model is running on encrypted data unless the full implementation is actually completed and evaluated.

---

## 8. Implementation Modules and Team Responsibilities

The project is divided into modules to make the work manageable.

### Module 1: Research Paper Analysis and Security Understanding

**Assigned to: Dhruv**

Tasks:

- Read and understand the NEXUS research paper.
- Study the NEXUS architecture.
- Understand its security assumptions.
- Identify the threat model.
- Review relevant Homomorphic Encryption concepts.
- Study relevant CKKS security literature.
- Identify the differences between NEXUS and our project.

Deliverables:

```text
docs/
├── paper-notes.md
└── threat-model.md
```

### Module 2: Project Setup and Development Environment

**Assigned to: Khushboo**

Tasks:

- Create the GitHub repository.
- Set up the project directory structure.
- Install Docker.
- Configure the Ubuntu container.
- Set up Python and the virtual environment.
- Install and verify OpenFHE.
- Document environment setup and dependency issues.

Completed work includes resolving the OpenFHE installation issue on the ARM64 environment by using an x86-64 Docker container with platform emulation.

### Module 3: Plaintext Transformer Baseline

**Assigned to: Dhruv**

Tasks:

- Load the SST-2 dataset.
- Set up DistilBERT.
- Run plaintext sentiment classification.
- Record predictions.
- Measure baseline accuracy.
- Measure plaintext inference time.
- Identify a suitable Transformer-related operation for comparison.

Planned files:

```text
src/plaintext/
├── load_dataset.py
├── distilbert_baseline.py
└── linear_layer.py
```

### Module 4: CKKS and OpenFHE Implementation

**Assigned to: Khushboo**

Tasks:

- Understand CKKS parameters.
- Generate encryption keys.
- Implement encrypted addition.
- Implement encrypted multiplication.
- Implement encrypted vector operations.
- Implement encrypted matrix operations.
- Measure numerical approximation error.
- Record performance measurements.
- Document implementation challenges.

Completed experiments include:

- Scalar addition.
- Scalar multiplication.
- Vector addition.
- Vector element-wise multiplication.
- Matrix multiplication.
- CKKS performance measurements.

### Module 5: Secure Inference Prototype

**Assigned to: Both**

Tasks:

- Design the client-server workflow.
- Implement client-side key generation.
- Implement client-side encryption.
- Keep the secret key on the client.
- Implement server-side encrypted computation.
- Return encrypted output.
- Implement client-side decryption.
- Verify that the server does not receive the secret key.

Planned components:

```text
src/
├── client/
└── server/
```

### Module 6: Evaluation and Security Analysis

**Assigned to: Both**

Khushboo's responsibilities:

- Measure key generation time.
- Measure encryption time.
- Measure encrypted computation time.
- Measure decryption time.
- Record ciphertext size and memory usage where possible.
- Compare CKKS configurations.
- Analyze performance overhead.

Dhruv's responsibilities:

- Run the plaintext DistilBERT baseline.
- Record prediction results.
- Record plaintext accuracy.
- Compare plaintext and decrypted outputs.

Shared responsibilities:

- Calculate numerical error.
- Compare plaintext and encrypted results.
- Analyze performance overhead.
- Discuss privacy guarantees.
- Discuss metadata leakage.
- Document security limitations.
- Prepare graphs and result tables.

### Module 7: Documentation and Final Presentation

**Assigned to: Both**

Tasks:

- Maintain README.md.
- Maintain PROJECT_PLAN.md.
- Document experiments.
- Prepare the final report.
- Prepare graphs and tables.
- Record the approximately 10-minute project presentation.
- Add the presentation link to the GitHub repository.

---

## 9. Tools and Technologies

| Component | Technology |
|---|---|
| Programming Language | Python |
| Containerization | Docker |
| Container OS | Ubuntu 24.04 |
| Encryption Library | OpenFHE |
| HE Scheme | CKKS |
| AI/ML Model | DistilBERT |
| Dataset | SST-2 |
| Numerical Operations | NumPy |
| Version Control | Git and GitHub |
| Experiment Results | CSV |
| Documentation | Markdown |
| Development Environment | Local MacBook Air |

### Why Docker?

We initially attempted to install OpenFHE in an ARM64 environment because our MacBook Air uses Apple Silicon.

However, the available Python OpenFHE package did not work correctly in that ARM64 environment.

We therefore used Docker with x86-64 platform emulation.

This provides a consistent Linux environment for running OpenFHE.

Docker is being used for environment consistency and compatibility, not because the project currently requires an AWS cloud server.

---

## 10. Work Completed So Far

This section records the experiments and implementation completed to date.

### 10.1 Development Environment Setup

Completed:

- Created the GitHub repository.
- Installed Docker.
- Configured an Ubuntu 24.04 container.
- Configured an x86-64 environment using Docker platform emulation.
- Installed Python development dependencies.
- Created a Python virtual environment.
- Installed OpenFHE.
- Verified that OpenFHE imports successfully.

OpenFHE version:

```text
1.5.1.0.24.4
```

Python version:

```text
Python 3.12.3
```

### 10.2 CKKS Addition Experiment

File:

```text
src/he/ckks_demo.py
```

Experiment:

```text
Encrypted 5 + Encrypted 3

Decrypted result ≈ 8
```

Result:

<text>Successful</text>

This experiment verified that basic encrypted addition works using OpenFHE.

### 10.3 CKKS Multiplication Experiment

File:

```text
src/he/ckks_multiplication.py
```

Experiment:

```text
Encrypted 5 × Encrypted 3

Decrypted result ≈ 15
```

Result:

<text>Successful</text>

This experiment verified basic encrypted multiplication.

### 10.4 CKKS Performance Experiment

File:

```text
src/he/ckks_performance.py
```

The experiment performed 10 runs of encrypted scalar multiplication.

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

Output:

```text
experiments/he_results/ckks_results.csv
```

These results provide an initial measurement of the cost of encrypted scalar computation.

Key generation was not included in these per-run measurements.

### 10.5 CKKS Vector Experiment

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

Result:

<text>Successful</text>

This experiment demonstrated encrypted operations on multiple numerical values.

### 10.6 CKKS Matrix Multiplication Experiment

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

The decrypted result closely matches the plaintext result.

Important implementation note:

This experiment uses a simple scalar-per-element ciphertext approach. It is not an optimized packed CKKS matrix multiplication implementation.

### 10.7 CKKS Matrix Performance Experiment

File:

```text
src/he/ckks_matrix_performance.py
```

This experiment compares plaintext matrix multiplication with an encrypted matrix multiplication implementation.

Plaintext output:

```text
[
    [19, 22],
    [43, 50]
]
```

Decrypted encrypted output:

```text
[
    [18.999999999994344, 21.999999999985413],
    [43.00000000003186, 50.00000000001103]
]
```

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

Output:

```text
experiments/he_results/ckks_matrix_performance.csv
```

Important notes:

- This is a preliminary single-run experiment.
- Key generation includes evaluation multiplication key generation.
- Encryption covers eight scalar matrix elements.
- The plaintext matrix computation is very small.
- The timing comparison should not be treated as a general performance ratio.
- Additional repeated experiments and larger input sizes are required.

### 10.8 Existing Experiment Documentation

The following documentation files have been created:

```text
docs/
├── ckks-experiment-notes.md
├── ckks-vector-experiment.md
├── ckks-matrix-experiment.md
└── ckks-matrix-performance.md
```

These files describe the experiments and their results.

---

## 11. Current Project Status

We completed the encrypted classifier prototype, evaluation, security analysis, final report and recorded presentation.

| Component | Status | Responsible |
|---|---|---|
| GitHub repository setup | Completed | Khushboo |
| Docker environment setup | Completed | Khushboo |
| OpenFHE installation | Completed | Khushboo |
| CKKS addition | Completed | Khushboo |
| CKKS multiplication | Completed | Khushboo |
| CKKS scalar performance experiment | Completed | Khushboo |
| CKKS vector operations | Completed | Khushboo |
| CKKS matrix multiplication | Completed | Khushboo |
| CKKS matrix performance experiment | Completed | Khushboo |
| NEXUS paper analysis | Completed | Dhruv |
| Threat model documentation | Completed | Dhruv |
| Plaintext DistilBERT baseline | Completed | Dhruv |
| SST-2 dataset evaluation | Completed | Dhruv |
| Selected Transformer linear operation | Completed | Both |
| Client-side encryption workflow | Completed | Both |
| Server-side encrypted computation | Completed | Both |
| Encrypted output return | Completed | Both |
| Client-side decryption workflow | Completed | Both |
| Security analysis | Completed | Both |
| Accuracy and performance comparison | Completed | Both |
| Final report | Completed | Both |
| Final recorded presentation | Completed | Both |

---

## 12. Original Implementation Plan

The steps below preserve our original plan. Section 11 records the final status, and Section 17 summarizes the results.

### Step 1: Complete Plaintext AI Baseline

Dhruv will:

- Load the SST-2 dataset.
- Set up DistilBERT.
- Run sentiment classification.
- Record predictions.
- Measure baseline accuracy.
- Measure inference time.
- Save baseline results.

### Step 2: Select a Transformer-Related Operation

We will identify a suitable linear operation from the Transformer computation pipeline.

Initial target:

```text
Y = XW + b
```

We will first implement this operation in plaintext.

Then we will explore its CKKS equivalent.

### Step 3: Implement Client-Side Encryption

The client will:

- Generate CKKS keys.
- Convert the input into numerical values.
- Encrypt the numerical input.
- Retain the secret key locally.

### Step 4: Implement Server-Side Computation

The server will:

- Receive encrypted input.
- Load the CKKS context, EvalSum keys, key tag, plaintext weights and bias.
- Perform the selected encrypted operation.
- Return encrypted output.

The server will not receive the secret key.

### Step 5: Implement Client-Side Decryption

The client will:

- Receive encrypted output.
- Decrypt it using the secret key.
- Recover the numerical result.
- Compare the result with the plaintext computation.

### Step 6: Evaluate Accuracy

We will compare:

- Plaintext computation results.
- Decrypted encrypted computation results.
- Absolute numerical error.
- Relative numerical error where appropriate.
- Prediction agreement, if the selected operation supports a meaningful prediction comparison.

### Step 7: Evaluate Performance

We will measure:

- Key generation.
- Encryption.
- Encrypted computation.
- Decryption.
- Ciphertext size.
- Memory consumption where possible.

We will repeat experiments to obtain more reliable measurements.

### Step 8: Complete Security Analysis

We will document:

- Threat model.
- Confidentiality objectives.
- Secret-key protection.
- Relevant CKKS security assumptions.
- IND-CPA security connection.
- Metadata leakage.
- Security limitations.

### Step 9: Prepare Final Results

We will create:

- Comparison tables.
- Performance graphs.
- Numerical accuracy results.
- Security analysis.
- Final report.

### Step 10: Record Final Presentation

We will prepare an approximately 10-minute recorded presentation covering the project and its results.

---

## 13. Challenges and Solutions

### Challenge 1: OpenFHE Installation on Apple Silicon

Our MacBook Air uses Apple Silicon (`arm64`).

The initial OpenFHE Python installation did not work correctly in the ARM64 environment.

Error:

```text
ModuleNotFoundError: No module named 'openfhe.openfhe'
```

Solution:

We used an x86-64 Docker container with platform emulation.

```bash
docker run -it \
  --name secure-transformer-amd64 \
  --platform linux/amd64 \
  -v "$PWD":/workspace \
  -w /workspace \
  ubuntu:24.04 bash
```

See [README Section 11](README.md#11-fresh-classifier-run) for the Ubuntu packages, Python environment, pinned OpenFHE dependencies and test commands to run inside the container.

After installation, the OpenFHE import worked successfully.

### Challenge 2: Understanding CKKS Operations

Initially, we started with basic encrypted addition and multiplication.

We gradually extended the implementation to vector and matrix operations.

This helped us understand how CKKS works with encrypted numerical values before moving toward more complex Transformer-related computations.

### Challenge 3: Matrix Multiplication

Matrix multiplication requires multiple additions and multiplications.

Our initial implementation needed correction to produce the expected result.

We corrected the implementation and verified the decrypted matrix result against the plaintext result.

The current implementation is a simple experimental version rather than an optimized matrix multiplication system.

### Challenge 4: Performance Overhead

Encrypted computation is significantly more expensive than ordinary plaintext computation in our initial experiments.

This is expected because Homomorphic Encryption introduces additional cryptographic operations and data structures.

We are recording individual stages separately to understand where the overhead occurs.

### Challenge 5: Transformer Compatibility

A standard Transformer cannot simply be executed unchanged on CKKS ciphertexts.

Operations such as Softmax, GELU, and Layer Normalization require additional techniques or approximations.

Our solution is to begin with selected operations, especially linear computation, and evaluate them separately.

---

## 14. Security Scope and Limitations

Security is an important part of our project.

We will clearly define what our prototype protects and what it does not protect.

### 14.1 Threat Model

Our initial threat model assumes an honest-but-curious server.

The server:

- Follows the protocol.
- Receives encrypted input.
- Performs the requested computation.
- Returns encrypted output.
- May attempt to learn information from the data it receives.

The server is not assumed to have the client's secret key.

### 14.2 Security Objectives

Our main objective is to protect the confidentiality of the client's numerical input during server-side computation.

The workflow aims to ensure:

- The client encrypts input before sending it to the server.
- The server processes ciphertext rather than plaintext input.
- The secret key remains on the client.
- The server returns encrypted output.
- Only the client decrypts the result.

### 14.3 Key Management

The secret key is generated and retained by the client.

In the separate-process test, only the EvalSum evaluation keys are transmitted as key material. The public key and EvalMult evaluation key stay on the client.

The secret key must never be transmitted to the server.

### 14.4 Metadata Leakage

Homomorphic Encryption protects encrypted numerical content, but it does not automatically hide all information about a request.

The server may still observe:

- Ciphertext size.
- Number of requests.
- Request timing.
- Communication patterns.
- Information about the computation being performed.

These are potential metadata leakage channels and will be discussed in our security analysis.

### 14.5 Integrity and Correctness Limitations

Homomorphic Encryption provides confidentiality, but it does not automatically guarantee that the server performs the requested computation correctly.

A malicious server could return an incorrect ciphertext or an unexpected result.

Our initial prototype focuses on an honest-but-curious server and does not implement verifiable computation or malicious-server integrity protection.

### 14.6 Model Privacy

Our initial privacy objective focuses on protecting client input data.

Protecting model parameters from the client is not a primary objective of this prototype.

### 14.7 Security Claims

We will not claim that our implementation independently proves the security of CKKS.

We will explain the relevant security assumptions using established cryptographic literature.

Our experiments demonstrate functionality, numerical accuracy, and performance. They do not constitute a formal cryptographic security proof.

---

## 15. Expected Final Outcome

At the end of the project, we expect to deliver:

1. A working local-first CKKS prototype using OpenFHE.
2. Basic encrypted scalar, vector, and matrix operations.
3. A plaintext DistilBERT baseline using SST-2.
4. A prototype for selected encrypted Transformer-related computation, subject to implementation feasibility.
5. A client-server workflow where the secret key stays with the client.
6. Encrypted output returned from the server to the client.
7. Numerical accuracy comparisons.
8. Performance measurements for encryption, computation, and decryption.
9. A security analysis connected to provable security concepts.
10. A final report with graphs, tables, observations, and limitations.
11. An approximately 10-minute recorded presentation.

The final project will help us understand the practical trade-offs involved in using Homomorphic Encryption for privacy-preserving Transformer inference.

---

## 16. Final Presentation Requirements

The instructor requested an approximately 10-minute recorded video.

The presentation should cover the following:

### 1. Project Topic and Goal

- Introduce the project.
- Explain the privacy problem in AI inference.
- Explain why Homomorphic Encryption is relevant.
- Introduce the NEXUS research paper.

### 2. Provable Security Concepts

- Explain computational security.
- Explain relevant hardness assumptions.
- Explain IND-CPA confidentiality.
- Explain correctness of encrypted computation.
- Connect the course concepts to our implementation.
- Explain how our project differs from the related research.

### 3. Technical Implementation

- Explain CKKS.
- Explain OpenFHE.
- Show the client-server architecture.
- Explain key generation and key management.
- Demonstrate encrypted computation.
- Explain the AI/ML component.

### 4. Experiments and Results

- Show encrypted addition and multiplication.
- Show vector and matrix experiments.
- Present numerical approximation error.
- Present encryption, computation, and decryption times.
- Compare plaintext and encrypted results.
- Explain what the results indicate.

### 5. Challenges

- Explain the OpenFHE installation issue.
- Explain why Docker and x86-64 emulation were used.
- Explain the challenges of encrypted matrix computation.
- Explain why complete Transformer inference is difficult with CKKS.

### 6. Conclusion

- Summarize what we implemented.
- Discuss accuracy, security, and performance trade-offs.
- Explain current limitations.
- Discuss possible future improvements.

### Suggested Presentation Timing

| Section | Time |
|---|---:|
| Project Introduction | 1 minute |
| NEXUS and CKKS Background | 1 minute |
| Provable Security Concepts | 2 minutes |
| Architecture and Research Questions | 1 minute |
| Implementation | 2 minutes |
| Results and Evaluation | 1.5 minutes |
| Challenges | 1 minute |
| Conclusion | 0.5 minute |
| **Total** | **10 minutes** |

The [recorded presentation](README.md#2-final-project-presentation) is linked near the top of the README.

---

## 17. Conclusion

Inspired by NEXUS, we used OpenFHE and CKKS to evaluate the final linear layer of DistilBERT on encrypted features. The earlier layers ran in plaintext. The client packed 768 features into one ciphertext and decrypted the two logits returned by the server.

Across 872 SST-2 validation examples, all predictions agreed with the plaintext baseline. Both paths classified 794 examples correctly (91.06%). Encryption, server computation and decryption together took an average of 1.022 seconds per example in our setup.

The full evaluation ran in one process. We also tested a separate server process on one example, keeping the secret key and decrypted results on the client. Our security analysis covers an honest-but-curious server. Verifying that a malicious server returned the correct result remains open.

---
