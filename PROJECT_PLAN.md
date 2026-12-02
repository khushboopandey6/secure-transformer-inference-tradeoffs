
# Project Plan

# Evaluating the Accuracy–Security–Performance Trade-offs in Non-Interactive Secure Transformer Inference

## 1. Project Overview

**Research Paper:** NEXUS: Secure Transformer Inference Made Non-interactive

**Team Members:**
- Khushboo Pandey
- Dhruv

**Project Type:** Research and Implementation

**Implementation Approach:** Local-first prototype using Docker and OpenFHE

## 2. Project Goal

In this project, we want to explore how Homomorphic Encryption (HE) can help protect user data while running Transformer inference.

We are using the NEXUS research paper as the starting point for our work. Our goal is to understand how encrypted data can be processed without first decrypting it and how this affects accuracy, security, and performance.

We also want to connect this research with AI by using a Transformer model. For our initial AI baseline, we plan to use DistilBERT fine-tuned on the SST-2 sentiment classification dataset.

Our planned approach is:

1. The client takes text input from the user.
2. The text is converted into numerical representations.
3. The client encrypts the supported numerical input using CKKS.
4. The encrypted data is sent to the server.
5. The server performs selected computations directly on encrypted data.
6. The server returns the encrypted result to the client.
7. The client decrypts the result using its secret key.
8. The decrypted result is used to obtain the final prediction.

The main idea is that the server should not need access to the user's original input or secret key while performing the supported encrypted computations.

**We are not planning to reproduce the complete NEXUS system. Our focus is to implement and evaluate a manageable part of the problem.**

## 3. Research Objectives

Our main objectives are:

- Understand the NEXUS research paper and its approach to non-interactive secure inference.
- Learn how Homomorphic Encryption can be used for privacy-preserving computation.
- Explore the CKKS encryption scheme using OpenFHE.
- Build a normal Transformer inference baseline using DistilBERT.
- Implement selected encrypted numerical operations.
- Explore how encrypted computations can be used in a small Transformer-related prototype.
- Keep the user's secret key on the client side.
- Return encrypted computation results to the client.
- Compare plaintext and encrypted computation results.
- Evaluate the trade-offs between accuracy, security, and performance.
- Document the limitations of our prototype.

## 4. Project Architecture

We are following a local-first development approach.

Initially, the client and server components will run locally on the same MacBook using Docker. This allows us to develop and test the prototype without setting up a remote cloud server.

Docker provides a consistent environment for running the required libraries and experiments. It does not mean that the application is already deployed to AWS.

### Planned Client-Server Workflow

**Client Side:**
- User enters text.
- Text is converted into numerical representations.
- Client generates the required encryption keys.
- Client encrypts the supported input.
- Secret key remains with the client.
- Client sends ciphertext and required evaluation keys to the server.
- Client receives encrypted output.
- Client decrypts the output and obtains the result.

**Server Side:**
- Server receives encrypted input.
- Server receives the required evaluation keys.
- Server performs selected computations directly on ciphertext.
- Server does not receive the client's secret key.
- Server returns encrypted output to the client.

### Architecture Diagram

```text
              CLIENT
        (Local MacBook)
                 |
                 v
          User Text Input
                 |
                 v
          Tokenization /
        Numerical Encoding
                 |
                 v
          Generate Keys
                 |
                 v
        Encrypt Input (CKKS)
                 |
                 |
       Encrypted Input +
       Evaluation Keys
                 |
                 v
       ---------------------
              SERVER
       (Docker Container)
       ---------------------
                 |
                 v
       Receive Ciphertext
                 |
                 v
       Selected Encrypted
           Computations
                 |
                 v
        Return Ciphertext
                 |
                 |
       ---------------------
              CLIENT
       ---------------------
                 |
                 v
         Decrypt Output
                 |
                 v
          Final Result
```

The secret key will remain on the client side. The server will not receive it.

## 5. Project Modules and Responsibilities

We divided the project into seven modules so that both team members have clear responsibilities.

### Module 1: Research Paper Analysis and Security Understanding

**Assigned to: Dhruv**

**Tasks:**
- Read and understand the NEXUS research paper.
- Understand the main problem the paper is trying to solve.
- Study how non-interactive secure inference works.
- Understand the basics of Homomorphic Encryption and CKKS.
- Look at the security assumptions and threat model.
- Identify what information is protected and what information could still be exposed.
- Understand the limitations of the proposed approach.
- Explore the challenges of using HE with Transformer models.
- Review the main techniques used in the NEXUS paper.
- Identify which ideas can be implemented in our smaller prototype.

**Expected Deliverables:**
- `docs/paper-notes.md`
- `docs/threat-model.md`
- Notes explaining the main ideas of the research paper.
- Summary of the security assumptions and limitations.

### Module 2: Project Setup and Environment Configuration

**Assigned to: Khushboo Pandey**

**Tasks:**
- Create and organize the GitHub repository.
- Set up the Python development environment.
- Install the required libraries and dependencies.
- Explore the NEXUS GitHub repository and its setup requirements.
- Install and configure OpenFHE.
- Set up Docker to keep the development environment consistent.
- Test whether the required experiments can run locally.
- Configure the Ubuntu Docker container.
- Verify the Python and OpenFHE installations.
- Document the setup process so that other team members can follow it.
- Organize the project folders according to the planned structure.

**Expected Deliverables:**
- Working Python and Docker environment.
- OpenFHE installation and test.
- `README.md`
- Installation and setup instructions.
- Organized GitHub repository.

### Module 3: Plaintext Transformer Implementation

**Assigned to: Dhruv**

**Tasks:**
- Explore pretrained Transformer models.
- Set up DistilBERT for sentiment classification using SST-2.
- Load and prepare the dataset.
- Run the model normally without encryption.
- Measure the model's accuracy.
- Measure normal inference time.
- Record memory usage where possible.
- Save the results so we can compare them with our encrypted experiments later.
- Test the model with sample positive and negative sentences.
- Record the model's predictions.

**Expected Deliverables:**
- Working plaintext Transformer implementation.
- Baseline accuracy and inference time.
- Evaluation script or notebook.
- Sample predictions.
- Results saved in `results/raw/`.

### Module 4: Homomorphic Encryption and CKKS Implementation

**Assigned to: Khushboo Pandey**

**Tasks:**
- Understand how the CKKS encryption scheme works.
- Learn the encryption, evaluation, and decryption process.
- Explore OpenFHE examples and documentation.
- Test encryption and decryption using simple numerical values.
- Perform addition and multiplication on encrypted values.
- Test encrypted vector operations.
- Try small matrix computations using encrypted values.
- Explore how CKKS parameters affect numerical precision.
- Understand public keys, secret keys, and evaluation keys.
- Keep the secret key on the client side.
- Measure encryption, computation, and decryption time.
- Record ciphertext size and memory usage where possible.
- Compare plaintext and encrypted numerical results.
- Document the limitations of the current HE implementation.

**Expected Deliverables:**
- OpenFHE implementation.
- CKKS encryption and decryption examples.
- Encrypted addition and multiplication.
- Encrypted vector and matrix experiments.
- Initial performance results.
- Numerical error measurements.
- Experiment documentation.

### Module 5: Secure Inference Prototype

**Assigned to: Khushboo Pandey and Dhruv**

**Tasks:**
- Bring together the work from the plaintext and HE modules.
- Decide which Transformer-related operations we can realistically implement using CKKS.
- Design the client-server workflow.
- Implement encryption of supported numerical inputs on the client side.
- Send encrypted data and required evaluation keys to the server.
- Perform selected encrypted computations on the server.
- Return the encrypted result to the client.
- Decrypt the result on the client using the secret key.
- Make sure the server does not receive the secret key.
- Test the workflow using sample inputs.
- Compare encrypted computation results with plaintext results.
- Clearly document which operations are encrypted and which are still performed in plaintext.
- Connect the selected HE-compatible operations with the AI component where feasible.

**Expected Deliverables:**
- A working prototype for the selected operations.
- Client-side encryption and decryption.
- Server-side encrypted computation.
- Encrypted output returned to the client.
- Basic tests and validation results.
- Client-server workflow documentation.
- Description of the implemented and non-implemented operations.

### Module 6: Performance, Accuracy, and Security Evaluation

**Assigned to: Khushboo Pandey and Dhruv**

We will evaluate our implementation and compare it with the normal plaintext approach.

**Khushboo Pandey:**
- Measure encryption time.
- Measure homomorphic computation time.
- Measure decryption time.
- Record ciphertext size.
- Record memory usage where possible.
- Experiment with different CKKS parameters.
- Measure communication overhead.
- Analyze the performance cost of encrypted computation.
- Compare plaintext and encrypted arithmetic results.
- Document the limitations of the measurements.

**Dhruv:**
- Measure the accuracy of the plaintext model.
- Compare plaintext and decrypted numerical results.
- Calculate numerical approximation error.
- Check whether the predictions match.
- Measure normal inference time.
- Help organize the evaluation results.
- Analyze any differences in the model's predictions.

**Both Members:**
- Compare plaintext and encrypted computations.
- Analyze the performance overhead.
- Study how encryption affects accuracy.
- Review input and output privacy.
- Check how secret-key protection is handled.
- Discuss possible information leakage and security limitations.
- Prepare graphs and result tables.
- Summarize the overall accuracy, security, and performance trade-offs.

**Expected Deliverables:**
- Performance comparison.
- Accuracy and numerical error results.
- Security and privacy discussion.
- Graphs and tables.
- Analysis of the accuracy, security, and performance trade-offs.

### Module 7: Documentation and Final Presentation

**Assigned to: Khushboo Pandey and Dhruv**

**Khushboo Pandey:**
- Document the environment setup.
- Explain the OpenFHE and CKKS implementation.
- Document the experiments and performance results.
- Explain the client-server workflow.
- Help prepare the implementation section of the report.

**Dhruv:**
- Document the NEXUS paper analysis.
- Explain the threat model and security assumptions.
- Document the plaintext Transformer implementation.
- Help with the evaluation and security analysis.

**Both Members:**
- Combine and review the documentation.
- Prepare the final project report.
- Create presentation slides.
- Review the results and conclusions.
- Prepare for the final project demonstration.
- Make sure the GitHub repository is updated.

**Expected Deliverables:**
- Final project report.
- Updated GitHub repository.
- Presentation slides.
- Prototype demonstration.

---

## 6. Team Responsibility Summary

| Module | Work | Assigned To |
|---|---|---|
| 1 | Research Paper and Security Analysis | Dhruv |
| 2 | Project Setup and Environment | Khushboo |
| 3 | Plaintext Transformer Implementation | Dhruv |
| 4 | CKKS and OpenFHE Implementation | Khushboo |
| 5 | Secure Inference Prototype | Both |
| 6 | Performance, Accuracy and Security Evaluation | Both |
| 7 | Documentation and Presentation | Both |

## 7. Project Timeline

This is our tentative plan. We may adjust the timeline depending on the implementation and experiments.

| Phase | Activities | Assigned To |
|---|---|---|
| Phase 1 | Read and understand the NEXUS paper | Dhruv |
| Phase 2 | Set up GitHub, Python, Docker and OpenFHE | Khushboo |
| Phase 3 | Implement the plaintext Transformer baseline | Dhruv |
| Phase 4 | Implement and test CKKS operations | Khushboo |
| Phase 5 | Develop the secure inference prototype | Both |
| Phase 6 | Run experiments and collect results | Both |
| Phase 7 | Compare and analyze the results | Both |
| Phase 8 | Complete the report and presentation | Both |

## 8. Evaluation Metrics

We plan to compare the normal and encrypted approaches using the following metrics:

| Metric | What We Will Check |
|---|---|
| Accuracy | How accurately the model predicts sentiment |
| Prediction Agreement | Whether plaintext and decrypted predictions match |
| Numerical Error | Difference between plaintext and decrypted results |
| Encryption Time | Time needed to encrypt the input |
| Computation Time | Time needed to perform encrypted operations |
| Decryption Time | Time needed to decrypt the output |
| Ciphertext Size | How large the encrypted data is |
| Memory Usage | How much memory the experiments use |
| Communication Overhead | Additional cost of sending encrypted data |
| Performance Overhead | How much slower encrypted computation is |
| Security | Input/output privacy, secret-key protection and possible information leakage |

## 9. Tools and Technologies

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| OpenFHE | Homomorphic Encryption implementation |
| CKKS | Approximate Homomorphic Encryption scheme |
| PyTorch | Machine learning framework |
| Hugging Face Transformers | Working with Transformer models |
| DistilBERT | Sentiment classification model |
| SST-2 | Sentiment classification dataset |
| Docker | Setting up a consistent local environment |
| Ubuntu | Operating system inside the Docker container |
| Jupyter Notebook | Running experiments and analyzing results |
| GitHub | Code management and team collaboration |
| AWS EC2 | Possible future deployment and cloud experiments |

## 10. Repository Structure

```text
secure-transformer-inference-tradeoffs/
│
├── README.md
├── PROJECT_PLAN.md
├── requirements.txt
│
├── docs/
│   ├── paper-notes.md
│   ├── threat-model.md
│   └── protocol-design.md
│
├── configs/
│   └── ckks/
│
├── data/
│   └── README.md
│
├── src/
│   ├── plaintext/
│   ├── he/
│   ├── server/
│   └── evaluation/
│
├── experiments/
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

## 11. Important Points

- We will first test the plaintext AI model and CKKS operations separately.
- We will start with small examples before moving to more complex operations.
- We are not claiming that the complete DistilBERT model will run on encrypted data.
- We will focus on selected Transformer-related operations that can realistically be tested with CKKS.
- The secret key will stay with the client.
- The server will receive encrypted input and return encrypted output.
- We will document any operations that still need to run in plaintext.
- We will use the same test inputs wherever possible for a fair comparison.
- We will explain the security assumptions and limitations of our implementation.
- Our first version will focus on protecting the user's input and prediction. Hiding the model parameters is outside our initial scope.
- Our current experiments use Docker locally on an Apple Silicon MacBook.
- The OpenFHE experiments were run in an x86-64 emulated Docker environment, so we will mention this when discussing performance results.
- AWS EC2 can be considered later if we have enough time to extend the project to a remote server.
- We will not claim that Homomorphic Encryption alone guarantees the correctness or integrity of the server's computation.
- We will also consider possible metadata leakage, such as ciphertext size, request patterns and execution time.

---

## 12. Current Project Status

This section shows what we have completed so far and what is still pending. We will keep updating it as we make progress.

### Research and Planning

- [x] Selected the NEXUS research paper.
- [x] Finalized the project title.
- [x] Created the GitHub repository.
- [x] Divided the project modules and responsibilities.
- [ ] Complete the research paper analysis.
- [ ] Finalize the threat model.
- [ ] Finalize the client-server protocol design.

### Environment Setup

- [x] Set up Docker.
- [x] Created the Python virtual environment.
- [x] Installed OpenFHE.
- [x] Successfully tested the OpenFHE import.
- [x] Verified OpenFHE in the x86-64 Docker environment.
- [ ] Complete the final repository structure.
- [ ] Finalize README and setup instructions.
- [ ] Organize all source files and experiment results.

### AI Implementation

- [ ] Load and prepare the SST-2 dataset.
- [ ] Implement the DistilBERT plaintext baseline.
- [ ] Measure baseline accuracy.
- [ ] Measure normal inference time.
- [ ] Record memory usage.
- [ ] Save the baseline results.

### Homomorphic Encryption Implementation

- [x] Tested CKKS encrypted addition.
- [x] Tested CKKS encrypted multiplication.
- [x] Implemented encrypted vector addition and multiplication.
- [x] Implemented a small encrypted 2×2 matrix multiplication.
- [x] Ran initial CKKS performance experiments.
- [x] Recorded initial numerical approximation error.
- [x] Saved initial CKKS experiment results.
- [x] Documented the small matrix performance experiment.
- [ ] Test larger matrices.
- [ ] Experiment with different CKKS parameters.
- [ ] Implement client-side key management.
- [ ] Explore more complex encrypted operations.

### Secure Inference Prototype

- [ ] Finalize the client-server protocol.
- [ ] Implement client-side input encryption.
- [ ] Implement server-side encrypted computation.
- [ ] Return encrypted output from the server.
- [ ] Implement client-side output decryption.
- [ ] Connect selected HE-compatible operations with the AI component.
- [ ] Test the complete client-server workflow.
- [ ] Verify that the server does not receive the secret key.

### Evaluation

- [ ] Compare plaintext and decrypted predictions.
- [ ] Measure numerical error and prediction agreement.
- [ ] Compare encryption and computation overhead.
- [ ] Measure decryption time.
- [ ] Record ciphertext size.
- [ ] Measure communication overhead.
- [ ] Complete the security and privacy analysis.
- [ ] Prepare graphs and result tables.
- [ ] Document experimental limitations.

### Final Deliverables

- [ ] Complete project documentation.
- [ ] Update the GitHub repository.
- [ ] Complete the final report.
- [ ] Prepare presentation slides.
- [ ] Prepare the final prototype demonstration.
- [ ] Review the final results and conclusions.

## 13. Work Completed So Far

The following work has already been completed as part of the initial implementation.

### Environment and Setup

- Created the project GitHub repository.
- Set up Docker on an Apple Silicon MacBook.
- Created an Ubuntu Docker development environment.
- Configured a Python virtual environment.
- Installed OpenFHE successfully in the x86-64 emulated Docker environment.
- Verified that OpenFHE can be imported successfully.

### CKKS Experiments

- Implemented CKKS encrypted addition.
- Implemented CKKS encrypted multiplication.
- Tested encrypted vector addition.
- Tested encrypted vector multiplication.
- Implemented a small 2×2 encrypted matrix multiplication.
- Ran an initial scalar CKKS performance experiment.
- Ran an initial 2×2 matrix performance experiment.
- Saved experiment results in CSV files.
- Recorded numerical approximation errors.
- Added experiment notes to the documentation.

### Current Experiment Files

```text
src/
└── he/
    ├── ckks_demo.py
    ├── ckks_multiplication.py
    ├── ckks_performance.py
    ├── ckks_vector.py
    ├── ckks_matrix.py
    └── ckks_matrix_performance.py

experiments/
└── he_results/
    ├── ckks_results.csv
    └── ckks_matrix_performance.csv

docs/
├── ckks-experiment-notes.md
├── ckks-vector-experiment.md
├── ckks-matrix-experiment.md
└── ckks-matrix-performance.md
```

These experiments are initial demonstrations of selected CKKS operations. They do not yet represent a complete encrypted Transformer inference system.

### Initial Performance Results

Our initial 2×2 matrix experiment produced the following results:

| Measurement | Result |
|---|---:|
| Plaintext computation | 0.19071 ms |
| Key generation | 116.196 ms |
| Encryption | 350.523 ms |
| Encrypted computation | 315.652 ms |
| Decryption | 193.955 ms |
| Average numerical error | 1.578293051807e-11 |

The encrypted result was approximately:

```text
[[19.0, 22.0],
 [43.0, 50.0]]
```

The plaintext result was:

```text
[[19.0, 22.0],
 [43.0, 50.0]]
```

These measurements come from an initial experiment using a very small matrix and a single run. They should not be treated as general performance results. The experiments were conducted in an x86-64 emulated Docker environment on Apple Silicon.

We will perform more experiments with different inputs and CKKS configurations before drawing final conclusions.

---

## 14. Expected Final Outcome

By the end of this project, we aim to:

- Understand the main ideas behind NEXUS and non-interactive secure inference.
- Build a working plaintext Transformer baseline.
- Demonstrate selected CKKS encrypted operations using OpenFHE.
- Develop a small client-server prototype for encrypted computation.
- Keep the user's secret key on the client side.
- Return encrypted computation results to the client.
- Compare plaintext and encrypted results.
- Evaluate accuracy, numerical error, encryption overhead and computation time.
- Discuss the security assumptions and limitations of the prototype.
- Present our findings through a final report and demonstration.

Our main focus is to understand and demonstrate the trade-offs involved in privacy-preserving Transformer inference rather than reproduce a complete production-ready secure inference system.
