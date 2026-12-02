
# Project Plan

## Evaluating the Accuracy–Security–Performance Trade-offs in Non-Interactive Secure Transformer Inference

---

## 1. Project Overview

This project explores privacy-preserving Transformer inference using Homomorphic Encryption (HE), with a focus on the CKKS encryption scheme.

The main idea is to allow a client to send encrypted numerical data to a server, let the server perform selected computations without decrypting the data, and return an encrypted result to the client.

The client keeps the secret key and decrypts the result locally.

Our project is inspired by the research paper **NEXUS: Secure Transformer Inference Made Non-interactive**. However, we are not trying to reproduce the complete NEXUS system. Instead, we want to build a smaller prototype and evaluate the accuracy, performance overhead, and privacy properties of selected CKKS-based computations.

We also want to connect the cryptography implementation with an AI/ML task using DistilBERT and the SST-2 sentiment classification dataset.

### Project Scope

We are not planning to reproduce the complete NEXUS system. Our focus is to implement and evaluate a manageable part of the problem.

Our implementation will initially use a local-first development environment with Docker and OpenFHE. AWS EC2 may be considered as a future extension, but it is not part of our current implementation scope.

---

## 2. Project Goals

The main goals of this project are:

1. Understand how non-interactive secure inference works.
2. Understand CKKS Homomorphic Encryption and its limitations.
3. Implement basic encrypted arithmetic operations using OpenFHE.
4. Explore encrypted vector and matrix computations.
5. Build a plaintext Transformer baseline using DistilBERT.
6. Implement selected Transformer-related computations using CKKS.
7. Design a client-server workflow where the server processes encrypted data.
8. Compare plaintext and encrypted computation results.
9. Evaluate numerical accuracy, performance overhead, and security/privacy limitations.
10. Document the challenges and practical limitations of encrypted Transformer inference.

---

## 3. Research Questions

Our project focuses on three main research questions.

### RQ1: Accuracy

**How does CKKS-based encrypted computation affect the numerical accuracy and prediction quality of selected Transformer-related operations compared with their plaintext equivalents?**

What we will investigate:

- Compare plaintext and decrypted CKKS computation results.
- Measure numerical approximation error.
- Investigate how CKKS parameters affect numerical precision.
- Compare plaintext and encrypted results for selected Transformer-related computations.
- Evaluate prediction agreement and classification accuracy when the encrypted prototype supports a complete prediction path.

Planned measurements:

- Plaintext output.
- Decrypted CKKS output.
- Absolute numerical error.
- Relative numerical error.
- Prediction agreement.
- Classification accuracy, where applicable.

### RQ2: Performance

**What computational and resource overhead does Homomorphic Encryption introduce when performing selected Transformer-related operations?**

What we will investigate:

- Time required for CKKS key generation.
- Encryption time.
- Homomorphic computation time.
- Decryption time.
- Plaintext versus encrypted execution time.
- Impact of different CKKS configurations.
- Impact of input and matrix sizes.
- Memory consumption and ciphertext size.

Planned measurements:

- Key generation time.
- Encryption time.
- Encrypted computation time.
- Decryption time.
- Total processing time.
- Ciphertext size.
- Memory usage, where practical.
- Average runtime and variation across repeated experiments.

### RQ3: Security and Privacy

**What privacy guarantees does our client-server CKKS workflow provide, and what information may still be exposed to an honest-but-curious server?**

What we will investigate:

- How the client's original input is protected.
- Why the secret key must remain with the client.
- How the server performs supported computations without decrypting the input.
- Whether the output remains encrypted when returned to the client.
- What information may still be visible to the server.
- What security assumptions CKKS relies on.
- Limitations of Homomorphic Encryption.

Security considerations:

- The client generates and retains the secret key.
- The server receives ciphertext and the required public/evaluation keys.
- The server must not receive the secret key.
- The server should not need the original plaintext input.
- The server returns an encrypted result.
- The client decrypts the returned result.

We will also consider possible metadata leakage, including ciphertext size, request frequency, timing, and communication patterns.

**Important:** CKKS provides confidentiality for supported encrypted computations under its security assumptions. It does not automatically guarantee that a server returns a correct result. Verifiable computation and protection against a malicious server are outside our initial implementation scope.

---

## 4. Research Background and Related Work

### Main Research Paper

**NEXUS: Secure Transformer Inference Made Non-interactive**

NEXUS provides the research foundation for our project. It investigates how Transformer inference can be performed using Homomorphic Encryption without requiring repeated client-server interaction during computation.

We are studying the paper to understand:

- Non-interactive secure inference.
- Homomorphic Encryption.
- CKKS-based encrypted computation.
- Transformer operations under encryption.
- Security assumptions.
- Performance challenges.
- Practical limitations.

### How Our Project Differs from NEXUS

NEXUS develops a complete secure Transformer inference system with specialized techniques and optimizations.

Our project takes a smaller experimental approach.

| Area | NEXUS | Our Project |
|---|---|---|
| Main objective | Develop an efficient non-interactive secure Transformer inference system | Evaluate accuracy, performance, and privacy trade-offs |
| Implementation | Complete research system with specialized optimizations | Smaller prototype using OpenFHE and CKKS |
| Encrypted computation | Transformer inference with specialized handling of operations | Basic arithmetic, vectors, matrices, and selected Transformer-related operations |
| AI component | Research system's Transformer inference implementation | DistilBERT and SST-2 plaintext baseline |
| Accuracy evaluation | Paper's model evaluation | Compare plaintext and decrypted CKKS outputs |
| Performance evaluation | System-level evaluation | Measure individual encryption, computation, and decryption costs |
| Security analysis | NEXUS protocol and security design | Analyze our prototype's threat model and privacy limitations |
| Development environment | Research system environment | Local-first Docker environment |

Our contribution is not a new Homomorphic Encryption algorithm or a reproduction of the complete NEXUS system.

Our focus is a controlled implementation and evaluation of selected encrypted computations.

### Additional Literature

We will also review relevant research on:

- CKKS Homomorphic Encryption.
- Approximate arithmetic over encrypted data.
- Secure Transformer inference.
- Privacy-preserving machine learning.
- Efficient encrypted matrix operations.

---

## 5. Proposed System Architecture

Our system follows a client-server architecture.

Initially, both client and server will run locally on our MacBook using Docker. The purpose is to develop and test the prototype before considering remote deployment.

### Architecture Overview

```text
                 CLIENT
              (MacBook)
                   |
                   |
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
                   |
          Encrypted Input + Keys
                   |
                   v
        -------------------------
        |                       |
        |     SERVER            |
        |   (Docker Container)  |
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
                   |
            Encrypted Output
                   |
                   v
                 CLIENT
                   |
                   v
           Decrypt the Result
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
- Encrypt the numerical input.
- Send encrypted data and required evaluation material to the server.
- Receive encrypted output.
- Decrypt the result.
- Compare the decrypted result with the plaintext baseline.

### Server Responsibilities

- Receive encrypted input.
- Receive the required public/evaluation keys.
- Perform selected supported homomorphic operations.
- Avoid decrypting the client's input.
- Return encrypted results.

The server should never receive the client's secret key.

**Note:** This architecture describes the intended workflow. The complete client-server integration is still pending.

---

## 6. AI/ML Component

We plan to use a pretrained Transformer model for sentiment classification.

### Model

- DistilBERT
- Hugging Face Transformers
- PyTorch

### Dataset

- SST-2 (Stanford Sentiment Treebank)
- Binary sentiment classification:
  - Positive
  - Negative

### Example

Input:

```text
I really enjoyed this movie.
```

Expected classification:

```text
Positive
```

Another example:

```text
This movie was terrible.
```

Expected classification:

```text
Negative
```

### Plaintext Baseline

We will first implement normal DistilBERT inference without encryption.

The baseline will provide:

- Classification predictions.
- Model accuracy on the evaluation dataset.
- Inference time.
- Model resource usage, where practical.

### Encrypted Prototype

We will then investigate how selected Transformer-related numerical computations can be implemented using CKKS.

We will not assume that standard DistilBERT can run unchanged over ciphertext.

Operations such as Softmax, GELU, and LayerNorm require special treatment, approximations, or additional techniques.

Our initial goal is to implement a manageable encrypted operation, such as a small linear layer:

```text
Y = XW + b
```

We will compare its plaintext and decrypted CKKS outputs.

A complete encrypted DistilBERT implementation is outside our initial scope.

---

## 7. Implementation Modules and Team Responsibilities

### Module 1: Research Paper Analysis and Security Understanding

**Responsible: Dhruv**

Tasks:

- Read and understand the NEXUS research paper.
- Understand non-interactive secure inference.
- Study CKKS and Homomorphic Encryption concepts.
- Understand the threat model and security assumptions.
- Identify the main limitations of NEXUS and related work.
- Help define the research questions.

Deliverables:

```text
docs/paper-notes.md
docs/threat-model.md
```

### Module 2: Project Setup and Development Environment

**Responsible: Khushboo**

Tasks:

- Create and organize the GitHub repository.
- Set up the Python development environment.
- Install required dependencies.
- Set up Docker.
- Configure the Ubuntu development container.
- Install and test OpenFHE.
- Document environment setup and installation challenges.

Deliverables:

- GitHub repository.
- Docker development environment.
- Python virtual environment.
- OpenFHE installation documentation.

**Status: Completed (initial setup).**

### Module 3: Plaintext Transformer Implementation

**Responsible: Dhruv**

Tasks:

- Set up DistilBERT.
- Load the SST-2 dataset.
- Implement plaintext sentiment classification.
- Generate predictions.
- Measure baseline accuracy.
- Measure inference time.
- Save baseline results.

Deliverables:

```text
src/plaintext/distilbert_baseline.py
experiments/ai_results/
```

**Status: Pending / implementation to be confirmed.**

### Module 4: Homomorphic Encryption and CKKS Experiments

**Responsible: Khushboo**

Tasks:

- Understand CKKS encryption.
- Install and configure OpenFHE.
- Implement encrypted addition.
- Implement encrypted multiplication.
- Explore encrypted vector operations.
- Implement encrypted matrix multiplication.
- Measure encryption and computation performance.
- Study numerical approximation errors.

Deliverables:

```text
src/he/
experiments/he_results/
docs/ckks-experiment-notes.md
docs/ckks-vector-experiment.md
docs/ckks-matrix-experiment.md
docs/ckks-matrix-performance.md
```

**Status: Basic implementation and initial experiments completed.**

### Module 5: Secure Inference Prototype

**Responsible: Both**

Tasks:

- Design the client-server workflow.
- Implement client-side key generation.
- Keep the secret key on the client.
- Encrypt input data.
- Transfer ciphertext to the server.
- Implement selected encrypted computations on the server.
- Return encrypted results.
- Decrypt the results on the client.
- Test the complete workflow.

Deliverables:

```text
src/client/
src/server/
docs/protocol-design.md
```

**Status: Architecture planned; complete integration pending.**

### Module 6: Evaluation and Results

**Responsible: Both**

Khushboo:

- Measure key generation time.
- Measure encryption time.
- Measure homomorphic computation time.
- Measure decryption time.
- Compare plaintext and encrypted computation time.
- Measure numerical approximation error.
- Measure ciphertext size and memory usage where practical.
- Test different CKKS configurations.

Dhruv:

- Measure plaintext DistilBERT accuracy.
- Save classification predictions.
- Measure baseline inference time.
- Compare plaintext and encrypted predictions where supported.

Both:

- Compare experimental results.
- Analyze accuracy and performance trade-offs.
- Document privacy guarantees and limitations.
- Generate tables and graphs.
- Discuss experimental challenges.

Deliverables:

```text
src/evaluation/
results/raw/
results/figures/
docs/security-analysis.md
```

**Status: Initial CKKS measurements completed; full evaluation pending.**

### Module 7: Documentation and Final Presentation

**Responsible: Both**

Tasks:

- Update README.md.
- Update PROJECT_PLAN.md.
- Document implementation and experiments.
- Explain research questions and results.
- Prepare the final report.
- Prepare the approximately 10-minute recorded presentation.
- Include the Google Drive video link in the README.

Deliverables:

```text
README.md
PROJECT_PLAN.md
report/final-report.md
```

**Status: Documentation started; final report and video pending.**

---

## 8. Tools and Technologies

| Category | Tools / Technologies |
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
| Python environment | Python virtual environment |
| Version control | Git and GitHub |
| Data analysis | Python, CSV, Matplotlib |
| Future deployment option | AWS EC2 (optional, not currently implemented) |

---

## 9. Development Environment and Setup

Our development environment is local-first.

The project is being developed on a MacBook Air with Apple Silicon architecture.

### Why Docker?

We use Docker to create a consistent Linux environment for development and testing.

Docker helps us:

- Isolate project dependencies.
- Run an Ubuntu environment.
- Keep the development setup reproducible.
- Avoid installing every Linux dependency directly on macOS.
- Test the OpenFHE Python package in a controlled environment.

Docker is not an AWS EC2 instance.

Currently, our implementation is running locally. We are not claiming that the project is deployed to a cloud server.

### Docker Architecture

```text
MacBook Air (Apple Silicon)
          |
          v
       Docker
          |
          v
 Ubuntu 24.04 Container
          |
          v
    Python 3.12
          |
          v
   Python Virtual Environment
          |
          v
       OpenFHE
          |
          v
     CKKS Experiments
```

### Architecture Compatibility Challenge

Our MacBook uses ARM64 architecture.

The initial ARM64 container could not import the installed OpenFHE package because the available native binary was not compatible with that environment.

To overcome this issue, we created an x86-64 Docker container using platform emulation.

Current container platform:

```text
linux/amd64
```

Current Python environment:

```text
Python 3.12.3
OpenFHE 1.5.1.0.24.4
```

OpenFHE import was successfully tested.

---

## 10. Work Completed So Far

This section records the actual implementation completed so far.

### 10.1 GitHub Repository and Project Setup

- Created the GitHub repository.
- Created the initial project structure.
- Set up Docker.
- Created the Ubuntu 24.04 container.
- Created a Python virtual environment.
- Installed OpenFHE.
- Successfully imported OpenFHE.

### 10.2 CKKS Addition Experiment

File:

```text
src/he/ckks_demo.py
```

Implemented:

- Created a CKKS context.
- Generated the required keys.
- Encrypted two numerical values.
- Performed addition on encrypted values.
- Decrypted the result.

Test:

```text
5 + 3 = 8
```

Result:

```text
Approximately 8.0
```

Status: Completed and tested.

### 10.3 CKKS Multiplication Experiment

File:

```text
src/he/ckks_multiplication.py
```

Implemented:

- Encrypted numerical values.
- Performed homomorphic multiplication.
- Decrypted the output.

Test:

```text
5 × 3 = 15
```

Result:

```text
Approximately 15.0
```

Status: Completed and tested.

### 10.4 CKKS Performance Experiment

File:

```text
src/he/ckks_performance.py
```

Implemented:

- Repeated encrypted multiplication 10 times.
- Measured encryption time.
- Measured encrypted computation time.
- Measured decryption time.
- Calculated numerical approximation error.
- Saved results to CSV.

File:

```text
experiments/he_results/ckks_results.csv
```

Initial average results:

| Measurement | Average |
|---|---:|
| Encryption time | 64.5475 ms |
| Encrypted computation time | 41.7921 ms |
| Decryption time | 47.0222 ms |
| Numerical error | Approximately 1.18 × 10⁻¹¹ |

Note:

These measurements are preliminary and were collected in an x86-64 emulated Docker environment on Apple Silicon.

Key generation was not included in the per-run measurements.

### 10.5 CKKS Vector Experiment

File:

```text
src/he/ckks_vector.py
```

Implemented encrypted vector operations.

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

### 10.6 CKKS Matrix Multiplication Experiment

File:

```text
src/he/ckks_matrix.py
```

Implemented a small 2×2 matrix multiplication experiment.

Input matrices:

```text
A = [[1, 2],
     [3, 4]]

B = [[5, 6],
     [7, 8]]
```

Expected output:

```text
[[19, 22],
 [43, 50]]
```

Encrypted computation produced approximately the same result.

This experiment encrypts the individual matrix elements and performs homomorphic multiplication and addition.

It is a small, unoptimized prototype. It does not yet implement efficient packed matrix multiplication.

Status: Completed and tested.

### 10.7 CKKS Matrix Performance Experiment

File:

```text
src/he/ckks_matrix_performance.py
```

Results file:

```text
experiments/he_results/ckks_matrix_performance.csv
```

The experiment compares plaintext and encrypted 2×2 matrix multiplication.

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
- Encrypted computation covers the operations used for the four output elements.
- The plaintext operation is extremely small, so the timings should not be treated as a general performance ratio.
- More repeated experiments and larger inputs are needed.

Status: Initial experiment completed; further evaluation pending.

### 10.8 Documentation Completed

The following experiment notes have been created:

```text
docs/ckks-experiment-notes.md
docs/ckks-vector-experiment.md
docs/ckks-matrix-experiment.md
docs/ckks-matrix-performance.md
```

These documents record the implementation, outputs, measurements, and current limitations.

---

## 11. Current Research and Implementation Status

| Component | Status |
|---|---|
| Research topic selection | Completed |
| NEXUS paper study | Started |
| Research questions | Defined |
| GitHub repository | Created |
| Docker setup | Completed |
| Ubuntu development environment | Completed |
| OpenFHE installation | Completed |
| CKKS addition | Completed |
| CKKS multiplication | Completed |
| CKKS vector operations | Completed |
| CKKS matrix multiplication | Completed |
| Initial CKKS performance measurement | Completed |
| Matrix performance documentation | Completed |
| DistilBERT baseline | Pending / Dhruv |
| SST-2 evaluation | Pending / Dhruv |
| Threat model documentation | In progress |
| Client-side key management | Planned |
| Client encryption workflow | Planned |
| Server-side encrypted computation | Planned |
| Encrypted output transfer | Planned |
| Client-side decryption workflow | Planned |
| Transformer-related encrypted linear layer | Planned |
| Accuracy comparison | Pending |
| Repeated performance experiments | Pending |
| Security and privacy evaluation | Pending |
| Final report | Pending |
| Presentation video | Pending |

---

## 12. Next Implementation Steps

Our next implementation tasks are:

### Step 1: Improve Existing CKKS Experiments

- Repeat matrix multiplication performance experiments.
- Run multiple repetitions.
- Record average and variation.
- Test different input sizes.
- Test different CKKS configurations.
- Save raw measurements to CSV.

### Step 2: Implement the Plaintext AI Baseline

- Load DistilBERT.
- Load SST-2.
- Run sentiment classification.
- Measure classification accuracy.
- Measure inference time.
- Save predictions and results.

### Step 3: Implement a Transformer-Related Encrypted Operation

Start with a small linear layer:

```text
Y = XW + b
```

Tasks:

- Implement plaintext linear computation.
- Implement the corresponding supported CKKS operations.
- Decrypt the encrypted result.
- Compare numerical error.
- Investigate the effect of CKKS parameters.

### Step 4: Build the Client-Server Workflow

- Generate keys on the client.
- Keep the secret key on the client.
- Encrypt input.
- Send ciphertext and evaluation material to the server.
- Perform selected encrypted operations.
- Return encrypted output.
- Decrypt output on the client.

### Step 5: Complete Evaluation

- Compare plaintext and encrypted results.
- Measure encryption overhead.
- Measure computation overhead.
- Measure decryption overhead.
- Compare numerical accuracy.
- Evaluate security and privacy limitations.
- Create graphs and tables.

---

## 13. Challenges and Solutions

### Challenge 1: OpenFHE Installation on Apple Silicon

Problem:

The initial ARM64 Docker environment could not import the installed OpenFHE package because its native binary was not compatible with the container architecture.

Solution:

We created an x86-64 Docker container using platform emulation and successfully installed and imported OpenFHE.

### Challenge 2: Understanding CKKS Approximation

Problem:

CKKS uses approximate arithmetic, so decrypted results may not be exactly equal to plaintext results.

Solution:

We implemented addition, multiplication, vector, and matrix experiments and measured numerical approximation errors.

### Challenge 3: Matrix Multiplication

Problem:

Our first matrix multiplication implementation did not correctly calculate the dot products.

Solution:

We corrected the implementation by encrypting the individual matrix elements and performing the required homomorphic multiplications and additions.

The resulting 2×2 matrix matched the expected plaintext result within a very small numerical error.

### Challenge 4: Performance Overhead

Problem:

Encrypted computation requires additional operations compared with ordinary plaintext computation.

Solution:

We created performance experiments to measure key generation, encryption, encrypted computation, and decryption separately.

More experiments are still needed to produce reliable performance comparisons.

### Challenge 5: Full Transformer Inference

Problem:

A complete Transformer includes operations such as attention, Softmax, GELU, and LayerNorm. These operations are not all straightforward to implement using CKKS.

Solution:

We are limiting the initial implementation to selected Transformer-related computations and will clearly document which operations are encrypted and which are not.

---

## 14. Security Scope and Limitations

Our initial security scope focuses on protecting user input and prediction output.

The model parameters are not a primary privacy target in the first prototype.

### What We Aim to Protect

- Original user input.
- Encrypted input sent to the server.
- Encrypted output returned by the server.
- Client secret key.

### What We Do Not Claim

- Complete protection against every possible attack.
- Protection of model parameters.
- Protection against a malicious server returning incorrect computations.
- Elimination of all metadata leakage.
- A complete production-ready secure Transformer system.
- A formal security proof for our own implementation.

We will document the security assumptions and limitations honestly.

---

## 15. Expected Final Outcome

At the end of this project, we aim to deliver:

1. A working local-first CKKS prototype using OpenFHE.
2. Tested encrypted arithmetic, vector, and matrix operations.
3. A plaintext DistilBERT sentiment-classification baseline.
4. A selected Transformer-related encrypted computation.
5. A client-server workflow that keeps the secret key on the client.
6. An encrypted output returned to the client.
7. Experimental results comparing plaintext and encrypted computations.
8. Accuracy, performance, and security analysis.
9. Documentation of challenges and limitations.
10. A final research report and recorded presentation.

Our final goal is to understand the practical trade-offs involved in using Homomorphic Encryption for privacy-preserving Transformer-related computation.

---

## 16. Final Presentation Requirements

The instructor requested an approximately 10-minute recorded project presentation.

The presentation should cover:

1. Project topic, motivation, and research goal.
2. Existing literature, especially NEXUS and CKKS.
3. Main provable security concepts and their intuition.
4. Mathematical and cryptographic background.
5. AI/ML component and implementation.
6. Experimental setup and results.
7. What we implemented beyond studying the research paper.
8. The hardest implementation challenge and how we addressed it.
9. Security limitations and future work.

### Suggested Presentation Timing

| Time | Topic |
|---|---|
| 0–1 min | Project introduction and motivation |
| 1–2 min | NEXUS and related research |
| 2–4 min | CKKS, Homomorphic Encryption, and security concepts |
| 4–5 min | Research questions and system architecture |
| 5–7 min | Implementation and experiment demonstrations |
| 7–8.5 min | Results and trade-off analysis |
| 8.5–9.5 min | Challenges and limitations |
| 9.5–10 min | Conclusion and future work |

The recorded video link should be added near the top of README.md once the recording is uploaded to Google Drive.

---

## 17. Conclusion

This project uses NEXUS as its research foundation but focuses on a smaller and more manageable implementation.

We have already set up the local Docker environment, installed OpenFHE, and implemented initial CKKS addition, multiplication, vector operations, and matrix multiplication experiments.

The next major goal is to connect these cryptographic experiments with the AI component and build a client-server prototype.

Through this work, we aim to evaluate three important aspects of privacy-preserving Transformer-related computation:

- Accuracy
- Performance
- Security and privacy

The project will focus on practical experiments, measurable results, and an honest discussion of the limitations of Homomorphic Encryption.

