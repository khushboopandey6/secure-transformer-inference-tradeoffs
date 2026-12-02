
# Project Plan

# Evaluating the Accuracy–Security–Performance Trade-offs in Non-Interactive Secure Transformer Inference

## 1. Project Overview

**Research focus:** NEXUS: Secure Transformer Inference Made Non-interactive

**Team members:**
- Khushboo Pandey
- Dhruv

**Project type:** Research and implementation

**Implementation approach:** Local-first prototype using Docker and OpenFHE

**Current scope:** Study the security ideas behind non-interactive secure inference and implement/evaluate a manageable set of CKKS encrypted computations. A complete encrypted Transformer is outside the current implementation claim.

## 2. Project Goal

In this project, we explore how Homomorphic Encryption (HE) can help protect user data during selected machine-learning computations. We use the NEXUS research paper as our main system-level reference and CKKS as the approximate homomorphic encryption scheme for our implementation experiments.

Our AI component is a planned plaintext baseline using DistilBERT fine-tuned on the SST-2 sentiment classification dataset. We will investigate how the AI workflow relates to encrypted numerical operations, while being careful not to claim that a standard DistilBERT model can run unchanged on CKKS ciphertexts.

Our intended workflow is:

1. The client takes text input from the user.
2. The input is tokenized or converted into numerical representations.
3. The client generates the required keys and encrypts the numerical values selected for the prototype.
4. The client sends ciphertext and required evaluation keys to the server.
5. The server performs selected supported computations directly on ciphertext.
6. The server returns encrypted output.
7. The client decrypts the output using its secret key.
8. The client interprets the decrypted result.

The secret key is intended to remain with the client. We will clearly document which parts are encrypted and which parts, if any, remain in plaintext.

**We are not planning to reproduce the complete NEXUS system. Our focus is to implement and evaluate a manageable part of the problem.**

## 3. Research Questions and Objectives

Our project is organized around these questions:

1. What problem does non-interactive secure Transformer inference address, and how does NEXUS approach it?
2. What security definitions and assumptions support the use of CKKS?
3. What selected numerical computations can we demonstrate using OpenFHE?
4. What numerical error and performance overhead appear in our experiments?
5. What parts of the intended inference workflow are protected, and what limitations or leakage remain?

Objectives:
- Understand NEXUS and its security model.
- Study CKKS, approximate arithmetic, and its security assumptions.
- Connect the implementation to provable-security concepts from the course.
- Build a plaintext DistilBERT/SST-2 baseline.
- Implement and test selected CKKS operations.
- Develop a small client/server encrypted-computation workflow if feasible.
- Compare plaintext and decrypted results where the same computation is implemented.
- Discuss accuracy, security, performance, and limitations without overstating the prototype.

## 4. Research Literature

### Primary system paper

**NEXUS: Secure Transformer Inference Made Non-interactive**

We will focus on:
- The privacy problem and system setting.
- The meaning of non-interactive inference in the paper.
- The main protocol design and use of cryptographic techniques.
- The threat model and security goals.
- The performance and implementation challenges.
- Which parts are realistic to reproduce or demonstrate in a smaller course project.

Paper: https://www.ndss-symposium.org/ndss-paper/secure-transformer-inference-made-non-interactive/

Code: https://github.com/zju-abclab/NEXUS

### Cryptographic foundation

**Cheon, Kim, Kim, and Song, “Homomorphic Encryption for Arithmetic of Approximate Numbers” (CKKS).**

We will use this work to understand approximate arithmetic on encrypted numerical values, including the correctness/approximation trade-off and the cryptographic assumptions behind the scheme.

DOI: https://doi.org/10.1007/978-3-319-70694-8_15

### How our project differs from the papers

NEXUS describes a larger secure-inference system. Our project is a smaller educational prototype. We are not claiming to reproduce the complete NEXUS protocol, all of its optimizations, or full encrypted Transformer inference. We use OpenFHE to implement foundational CKKS operations, study the relevant security concepts, and measure a limited set of computations. Any connection to a Transformer component will be described precisely and only claimed after it has been implemented and tested.

## 5. Connection to Provable Security

This section is a required academic deliverable because the course asks us to connect the project to provable security. It must explain definitions and proof ideas, not just describe that encryption is used.

### 5.1 IND-CPA security

We will explain the chosen-plaintext indistinguishability experiment:
- A challenger generates the public and secret keys.
- An adversary selects two permitted plaintext messages.
- The challenger encrypts one of the messages, selected by a hidden challenge bit.
- The adversary receives the ciphertext and tries to guess which message was encrypted.
- The scheme is IND-CPA secure if no efficient adversary can guess the hidden bit with a meaningful advantage over random guessing, under the stated security assumptions.

We will connect this definition to the privacy goal of preventing an observer without the secret key from learning which supported plaintext was encrypted.

### 5.2 RLWE assumption

We will explain the Ring Learning With Errors (RLWE) problem at a high level and why hardness assumptions of this type are used to construct lattice-based cryptographic schemes. We will identify the assumptions and parameter choices described by the CKKS literature and OpenFHE configuration used in our experiments. We will not claim to prove RLWE hardness.

### 5.3 Correctness and approximate arithmetic

For an exact homomorphic scheme, correctness is generally described as decrypting an evaluated ciphertext to the result of the corresponding plaintext operation. CKKS is an approximate scheme, so the decrypted result is expected to be close to the plaintext result, within an error determined by encoding, parameters, and computation depth.

We will demonstrate this with our encrypted arithmetic experiments and report numerical error.

### 5.4 Security proof intuition and reductions

We will summarize the proof strategy and assumptions presented in the CKKS reference and relevant NEXUS material at the level supported by the papers. We will distinguish:
- A formal theorem or reduction stated by a paper.
- Our explanation of the proof intuition.
- Our own implementation tests, which are empirical and are not cryptographic proofs.

We will not claim that we created a new proof or independently proved CKKS secure.

### 5.5 Threat model and limitations

Our initial focus is an honest-but-curious server: the server follows the protocol but may try to learn information from what it receives. We aim to keep the secret key on the client and protect supported encrypted inputs and outputs.

We will discuss:
- What the server receives (ciphertexts and necessary evaluation material).
- Why the server should not receive the secret key.
- Potential metadata leakage, such as ciphertext sizes, request patterns, and timing.
- The difference between confidentiality and integrity.
- Why HE alone does not guarantee that the server computed the correct answer.
- Which threats are outside the prototype's scope.

**Required documentation:** `docs/security-analysis.md` and `docs/threat-model.md`.

## 6. Project Architecture

We follow a local-first development approach. The current experiments run on an Apple Silicon MacBook using Docker. The OpenFHE Python package used for the experiments required an x86-64 emulated Ubuntu container.

Docker provides a consistent local environment. It is not an AWS EC2 deployment. A remote deployment may be considered as future work, but it is not required for the current prototype.

### Planned client/server workflow

**Client side**
- Accept user input.
- Convert supported input into numerical values.
- Generate keys.
- Keep the secret key locally.
- Encrypt supported values.
- Send ciphertext and required evaluation keys.
- Receive encrypted output.
- Decrypt output locally.

**Server side**
- Receive ciphertext and required evaluation keys.
- Perform selected supported operations on ciphertext.
- Return ciphertext.
- Never receive the client's secret key.

### Architecture diagram

```text
                 CLIENT
              (Local MacBook)
                     |
                     v
                User Input
                     |
                     v
         Tokenization / Numerical Encoding
                     |
                     v
              Generate CKKS Keys
                     |
                     v
              Encrypt Supported Input
                     |
                     v
          Ciphertext + Evaluation Keys
                     |
                     v
          -----------------------------
                  SERVER
             (Local Docker Container)
          -----------------------------
                     |
                     v
             Receive Ciphertext
                     |
                     v
         Selected Encrypted Computation
                     |
                     v
              Return Ciphertext
                     |
                     v
          -----------------------------
                  CLIENT
          -----------------------------
                     |
                     v
               Decrypt Output
                     |
                     v
             Interpret the Result
```

This is the intended workflow. It must not be described as a completed end-to-end client/server system until the integrated implementation has been run and verified.

## 7. Project Modules and Responsibilities

### Module 1: Research Paper and Security Analysis

**Assigned to: Dhruv (lead), with review from Khushboo**

Tasks:
- Read and summarize NEXUS.
- Explain the problem and non-interactive inference setting.
- Study the CKKS paper and relevant security background.
- Explain IND-CPA security and the security-game intuition.
- Explain the RLWE assumption at an appropriate level.
- Explain CKKS correctness and approximate arithmetic.
- Summarize relevant proof ideas and reductions from the papers without claiming a new proof.
- Identify the threat model, security goals, and possible leakage.
- Explain the difference between confidentiality and computation integrity.
- Identify what our smaller prototype does and does not implement.

Expected deliverables:
- `docs/paper-notes.md`
- `docs/threat-model.md`
- `docs/security-analysis.md`
- A short comparison of NEXUS/CKKS literature with our prototype.

### Module 2: Project Setup and Environment

**Assigned to: Khushboo Pandey**

Tasks:
- Create and organize the GitHub repository.
- Set up Python and dependencies.
- Configure Docker and Ubuntu.
- Investigate the native package architecture compatibility issue.
- Install OpenFHE and verify it can be imported.
- Document environment setup and reproducibility.
- Keep generated data, results, and source files organized.

Expected deliverables:
- Working local Docker/Python environment.
- OpenFHE installation and import test.
- README and setup instructions.
- Organized repository.

### Module 3: Plaintext Transformer Baseline

**Assigned to: Dhruv**

Tasks:
- Load DistilBERT fine-tuned for SST-2.
- Prepare or load the SST-2 dataset.
- Run normal, non-encrypted sentiment inference.
- Measure model accuracy using a clearly stated evaluation split.
- Measure inference time and memory where possible.
- Save sample predictions and raw results.
- Document the exact model checkpoint and evaluation procedure.

Expected deliverables:
- Plaintext baseline script or notebook.
- Saved accuracy and inference-time results.
- Sample predictions.
- Results in `results/raw/`.

### Module 4: Homomorphic Encryption and CKKS

**Assigned to: Khushboo Pandey**

Tasks:
- Study CKKS encoding, encryption, evaluation, and decryption.
- Use OpenFHE to test encryption and decryption.
- Implement encrypted addition and multiplication.
- Test encrypted vector operations.
- Implement small matrix computations.
- Record numerical approximation error.
- Measure encryption, computation, decryption, and key-generation time where applicable.
- Explore CKKS parameter effects when time permits.
- Document the limitations of the current experiments.

Expected deliverables:
- OpenFHE implementation files.
- Encrypted arithmetic, vector, and matrix examples.
- CSV experiment results.
- Numerical error measurements.
- Experiment notes.

### Module 5: Secure-Inference Prototype

**Assigned to: Khushboo Pandey and Dhruv**

Tasks:
- Select a small, clearly defined operation that can be supported by CKKS.
- Agree on what data is encrypted and what remains plaintext.
- Implement client-side key generation and encryption for supported inputs.
- Send ciphertext and required evaluation keys to the server.
- Implement selected server-side ciphertext computations.
- Return encrypted output.
- Decrypt the output on the client.
- Verify that the server process does not receive the secret key.
- Test the complete workflow.
- Connect to the AI baseline only if a technically valid integration is achieved.

Expected deliverables:
- A working prototype for the selected operation(s), if completed.
- Client/server protocol documentation.
- Tests demonstrating the data flow.
- Explicit list of encrypted and plaintext operations.
- Limitations and any incomplete integration documented honestly.

### Module 6: Evaluation and Analysis

**Assigned to: Both**

**Khushboo:**
- Measure encryption, evaluation, decryption, and key-generation time.
- Record ciphertext size and memory where possible.
- Compare plaintext and decrypted arithmetic outputs.
- Record numerical approximation error.
- Document the runtime environment and measurement limitations.

**Dhruv:**
- Measure the plaintext model's accuracy and inference time.
- Save model predictions and evaluation details.
- Compare predictions only if an equivalent encrypted inference path exists.
- Help analyze numerical and prediction differences.

**Both:**
- Compare results using the same inputs where appropriate.
- Analyze performance overhead.
- Discuss accuracy and numerical error.
- Explain security assumptions and possible leakage.
- Prepare graphs and tables.
- Avoid drawing broad conclusions from tiny or single-run experiments.

Expected deliverables:
- Reproducible experiment results.
- Tables and figures.
- Accuracy and numerical-error analysis where supported.
- Performance analysis.
- Security and privacy discussion.
- Limitations.

### Module 7: Documentation, Report, and Video Presentation

**Assigned to: Both**

**Khushboo:**
- Document Docker/OpenFHE setup and CKKS implementation.
- Document experiment methodology and measured results.
- Explain the prototype workflow and implementation limitations.
- Prepare implementation and performance sections.

**Dhruv:**
- Document NEXUS and CKKS literature.
- Prepare the provable-security explanation and threat model.
- Document the plaintext AI baseline.
- Prepare research and security sections.

**Both:**
- Review all claims and ensure they match completed work.
- Complete the final report.
- Prepare the project presentation.
- Record an approximately 10-minute video answering all five instructor questions.
- Upload the video to Google Drive with instructor-viewable permissions.
- Add the video link at the top of README.md.
- Verify that the repository contains the code, notes, results, and final deliverables.

Expected deliverables:
- Final report.
- Updated GitHub repository.
- Approximately 10-minute recorded video.
- Video link at the top of README.md.
- Project demonstration or screen recording.

## 8. Team Responsibility Summary

| Module | Work | Assigned to |
|---|---|---|
| 1 | Research literature and security analysis | Dhruv (lead), both review |
| 2 | Project setup and environment | Khushboo |
| 3 | Plaintext Transformer baseline | Dhruv |
| 4 | CKKS/OpenFHE experiments | Khushboo |
| 5 | Secure-inference prototype | Both |
| 6 | Evaluation and analysis | Both |
| 7 | Report and recorded presentation | Both |

## 9. Evaluation Metrics

| Metric | What we will measure or discuss |
|---|---|
| Model accuracy | Accuracy of the plaintext DistilBERT/SST-2 baseline |
| Prediction agreement | Agreement only where comparable plaintext and encrypted predictions exist |
| Numerical error | Difference between plaintext values and decrypted CKKS results |
| Key-generation time | Time to generate keys, including evaluation keys when measured |
| Encryption time | Time to encrypt supported inputs |
| Encrypted computation time | Time for the selected homomorphic operations |
| Decryption time | Time to decrypt outputs |
| Ciphertext size | Size of encrypted values or serialized messages |
| Memory usage | Memory consumed where measurable |
| Communication overhead | Cost of transferring ciphertext and evaluation material, if client/server transfer is implemented |
| Security | Security definitions, assumptions, key handling, threat model, and possible leakage |
| Performance overhead | Additional time and resources compared with equivalent plaintext arithmetic |

We will state the hardware, software versions, CKKS parameters, input sizes, number of repetitions, and measurement method alongside results. A single small experiment will be described as preliminary, not as a general benchmark.

## 10. Tools and Technologies

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| OpenFHE | Homomorphic encryption implementation |
| CKKS | Approximate homomorphic encryption scheme |
| Docker | Consistent local development environment |
| Ubuntu | Operating system inside the container |
| PyTorch | Machine-learning framework |
| Hugging Face Transformers | Transformer models and tokenization |
| DistilBERT | Planned plaintext sentiment-classification baseline |
| SST-2 | Sentiment classification dataset |
| Jupyter Notebook | Experiments and analysis |
| Git and GitHub | Version control and collaboration |
| AWS EC2 | Optional future remote deployment; not used in the current local-first experiments |

## 11. Repository Structure

```text
secure-transformer-inference-tradeoffs/
├── README.md
├── PROJECT_PLAN.md
├── docs/
│   ├── paper-notes.md
│   ├── threat-model.md
│   ├── security-analysis.md
│   ├── protocol-design.md
│   ├── ckks-experiment-notes.md
│   ├── ckks-vector-experiment.md
│   ├── ckks-matrix-experiment.md
│   ├── ckks-matrix-performance.md
│   └── challenges-and-solutions.md
├── configs/
│   └── ckks/
├── data/
│   └── README.md
├── src/
│   ├── plaintext/
│   ├── he/
│   ├── server/
│   └── evaluation/
├── experiments/
│   └── he_results/
├── results/
│   ├── raw/
│   └── figures/
├── tests/
└── report/
    └── final-report.md
```

This is the intended structure. We will only mark a file or component complete after it exists and contains the relevant work.

## 12. Important Scope and Security Notes

- We are not claiming to reproduce the complete NEXUS system.
- We are not claiming that standard DistilBERT runs unchanged on encrypted data.
- CKKS supports approximate arithmetic; numerical error is part of the evaluation.
- Our small encrypted matrix multiplication is a foundational arithmetic experiment, not a complete Transformer layer.
- The secret key is intended to remain on the client.
- The server may receive ciphertext and required evaluation keys, but not the secret key.
- Homomorphic encryption protects supported computations from direct plaintext exposure under its security assumptions; it does not automatically guarantee server honesty or computation integrity.
- We will discuss metadata leakage such as ciphertext size, timing, and request patterns.
- The initial scope focuses on user-input confidentiality for selected operations. Model-parameter privacy is outside the initial scope.
- Docker is being used locally on an Apple Silicon MacBook with x86-64 emulation for the OpenFHE environment. This is not an AWS deployment.
- Performance results from emulation and tiny inputs must be interpreted cautiously.

## 13. Current Project Status

This checklist reflects the work confirmed so far. We will update it as additional work is completed.

### Research and planning

- [x] Selected NEXUS as the primary system paper.
- [x] Finalized the project title and scope.
- [x] Created the GitHub repository.
- [x] Divided the project into modules and assigned responsibilities.
- [ ] Complete detailed NEXUS paper notes.
- [ ] Complete CKKS literature notes.
- [ ] Write the provable-security analysis (IND-CPA, RLWE, correctness, proof intuition).
- [ ] Finalize the threat model and leakage discussion.
- [ ] Finalize the protocol design.

### Environment setup

- [x] Set up Docker.
- [x] Created the Python virtual environment.
- [x] Installed OpenFHE.
- [x] Successfully tested the OpenFHE import.
- [x] Verified OpenFHE in the x86-64 emulated Docker environment.
- [ ] Complete and verify the final repository organization.
- [ ] Document reproducible setup instructions.

### AI implementation

- [ ] Load and prepare SST-2.
- [ ] Implement the DistilBERT plaintext baseline.
- [ ] Measure baseline accuracy.
- [ ] Measure inference time and memory where possible.
- [ ] Save predictions and baseline results.

### Homomorphic encryption implementation

- [x] Tested CKKS encrypted addition.
- [x] Tested CKKS encrypted multiplication.
- [x] Implemented encrypted vector addition and element-wise multiplication.
- [x] Implemented a small encrypted 2×2 matrix multiplication.
- [x] Ran an initial scalar CKKS performance experiment.
- [x] Ran an initial 2×2 matrix performance experiment.
- [x] Saved initial CKKS results in CSV files.
- [x] Recorded initial numerical approximation error.
- [x] Documented the CKKS experiments.
- [ ] Run repeated experiments for more reliable measurements.
- [ ] Test additional CKKS parameter configurations.
- [ ] Measure ciphertext size and memory use where feasible.

### Secure-inference prototype

- [ ] Finalize the protocol design.
- [ ] Implement client-side input encryption in the integrated workflow.
- [ ] Implement server-side computation on received ciphertext.
- [ ] Return encrypted output from the server.
- [ ] Implement client-side output decryption.
- [ ] Verify that the server does not receive the secret key.
- [ ] Connect a selected HE-compatible operation to the AI component, if feasible.
- [ ] Test and document the complete workflow.

### Evaluation and security analysis

- [ ] Complete the DistilBERT baseline measurements.
- [ ] Compare plaintext and decrypted outputs for equivalent operations.
- [ ] Measure numerical error and prediction agreement where applicable.
- [ ] Complete repeatable performance measurements.
- [ ] Record ciphertext size, memory, and communication overhead where feasible.
- [ ] Complete the provable-security explanation.
- [ ] Complete the threat model and privacy analysis.
- [ ] Prepare graphs, tables, and limitations.

### Final submission

- [ ] Complete `docs/paper-notes.md`.
- [ ] Complete `docs/security-analysis.md`.
- [ ] Complete `docs/threat-model.md`.
- [ ] Complete `docs/challenges-and-solutions.md`.
- [ ] Complete `report/final-report.md`.
- [ ] Prepare presentation slides or a clear screen-share outline.
- [ ] Record an approximately 10-minute video answering all five instructor questions.
- [ ] Upload the video to Google Drive with view access for the instructor.
- [ ] Add the video link at the very top of README.md.
- [ ] Check all repository links and final results before submission.

## 14. Work Completed So Far

### Environment and setup

- Created the project GitHub repository.
- Set up Docker on an Apple Silicon MacBook.
- Created an Ubuntu Docker development environment.
- Configured a Python virtual environment.
- Installed OpenFHE in the x86-64 emulated Docker environment.
- Verified that OpenFHE can be imported successfully.

### CKKS experiments

The following files and experiments have been reported as completed:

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

These are the experiment paths recorded during development. The files should be checked into the repository and verified before the final submission.

### Initial 2×2 matrix performance result

| Measurement | Result |
|---|---:|
| Plaintext computation | 0.19071 ms |
| Key generation (including evaluation-key generation) | 116.196 ms |
| Encryption | 350.523 ms |
| Encrypted computation | 315.652 ms |
| Decryption | 193.955 ms |
| Average numerical error | 1.578293051807 × 10⁻¹¹ |

Plaintext result:

```text
[[19.0, 22.0],
 [43.0, 50.0]]
```

Decrypted encrypted result (approximately):

```text
[[19.0, 22.0],
 [43.0, 50.0]]
```

These measurements came from a single initial run with a very small 2×2 matrix in an x86-64 emulated Docker environment on Apple Silicon. They are preliminary and are not representative of full Transformer inference. The plaintext and encrypted timings also measure very different amounts of work, so they should not be presented as a general speed ratio.

## 15. Challenges and How We Addressed Them

One of the main setup challenges was that the MacBook uses ARM64 (Apple Silicon), while the available OpenFHE Python package contained a native binary that was not compatible with the initial ARM64 container.

We investigated the architecture mismatch and created an x86-64 Ubuntu Docker container using platform emulation. After setting up the Python virtual environment and dependencies, OpenFHE installed and imported successfully.

Another implementation challenge occurred while testing the 2×2 encrypted matrix multiplication. The initial calculation did not correctly implement the required encrypted dot products. We revised the calculation to encrypt the individual matrix values, perform the required ciphertext multiplications and additions, and verify the decrypted output against the plaintext result.

We will include the commands, errors, fixes, and lessons learned in `docs/challenges-and-solutions.md`.

## 16. Instructor's Recorded Video Requirements

The instructor requested an approximately 10-minute recorded video. The video may be a screen recording, slides, whiteboard explanation, or another format; recording our faces is not required.

The video must address all five questions:

1. **Topic and literature:** What is the project goal? What existing research does it build on? Which papers did we focus on?
2. **Provable security:** Explain the relevant definitions, assumptions, and proof ideas understood from the course and papers. Explain how our project presentation or implementation differs from the papers and why.
3. **Complementary components:** Explain the mathematics, AI/ML connection, implementation, experiments, results, and related work.
4. **Hardest part:** Explain what was difficult, what we struggled with, and how we addressed it.
5. **Anything else:** Explain the scope, limitations, contributions, and any other relevant submission details.

Suggested timing:

| Time | Content |
|---|---|
| 0:00–1:00 | Project topic, goal, and motivation |
| 1:00–2:00 | NEXUS and CKKS research context |
| 2:00–5:00 | Provable security: IND-CPA, RLWE, correctness, proof intuition, threat model |
| 5:00–6:30 | Mathematics and AI/ML connection |
| 6:30–8:00 | Implementation and actual demonstrations |
| 8:00–9:00 | Experimental results and limitations |
| 9:00–9:40 | Hardest challenge and how we solved it |
| 9:40–10:00 | Contributions, limitations, and conclusion |

After recording:
- Upload the video to Google Drive.
- Set sharing permissions so the instructor can view it.
- Add the viewable video URL at the top of README.md.
- Open the link in a private/incognito browser or another account to check that it is accessible.

## 17. Expected Final Outcome

By the end of the project, we aim to:
- Explain the NEXUS research problem and its relationship to CKKS.
- Explain relevant provable-security definitions and assumptions.
- Present a working plaintext AI baseline, if completed.
- Demonstrate selected CKKS encrypted computations.
- Build and test a small client/server encrypted-computation workflow, if feasible.
- Report numerical error and performance measurements.
- Discuss the security model, leakage, and limitations.
- Submit a clear final report and the instructor-requested recorded video.

The main focus is to understand and evaluate a manageable part of privacy-preserving Transformer inference, rather than claim to have built a complete production-ready encrypted Transformer system.
