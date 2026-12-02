
# Evaluating the Accuracy–Security–Performance Trade-offs in Non-Interactive Secure Transformer Inference

> **Project video (approximately 10 minutes):** [Add Google Drive video link here after recording]
>
> Make sure the sharing setting allows the instructor to view the video.

## Project Information

- **Course:** Cryptography
- **Project type:** Research and implementation
- **Team members:** Khushboo Pandey and Dhruv
- **Implementation approach:** Local-first prototype using Docker and OpenFHE
- **Primary research paper:** *NEXUS: Secure Transformer Inference Made Non-interactive*

## About the Project

In this project, we are studying how Transformer inference can be performed while protecting a user's input data. When a person sends private text to a remote machine-learning service, the service normally needs access to the input in plaintext. This can create privacy concerns.

Homomorphic Encryption (HE) is one approach to this problem. It allows certain computations to be performed on encrypted numerical data without first decrypting it. We focus on the CKKS approximate homomorphic encryption scheme and use OpenFHE for our experiments.

Our research is based mainly on the NEXUS paper. We are studying its approach to non-interactive secure Transformer inference and implementing a smaller set of related operations that we can test within the scope of a course project.

**We are not planning to reproduce the complete NEXUS system. Our focus is to implement and evaluate a manageable part of the problem.**

Our initial AI baseline is planned around DistilBERT fine-tuned for sentiment classification on the SST-2 dataset. The encrypted arithmetic experiments completed so far are foundational CKKS demonstrations; they are not a complete encrypted DistilBERT implementation.

## Project Goals

- Understand the NEXUS approach to non-interactive secure inference.
- Study the CKKS scheme, its correctness properties, and its security assumptions.
- Connect the project to provable-security concepts covered in the course.
- Build a plaintext Transformer baseline using DistilBERT and SST-2.
- Demonstrate selected encrypted numerical operations using OpenFHE.
- Develop a small client/server workflow if the selected operations can be integrated reliably.
- Evaluate numerical error and the performance cost of encryption.
- Explain what the prototype protects, what it does not protect, and what information may still leak.

## Research Context and Papers

Our project focuses on the following research:

1. **NEXUS: Secure Transformer Inference Made Non-interactive.** This is the main system paper that motivates our project. We study its problem setting, protocol ideas, security model, and the challenges of secure Transformer inference.
   - Paper: https://www.ndss-symposium.org/ndss-paper/secure-transformer-inference-made-non-interactive/
   - Project repository: https://github.com/zju-abclab/NEXUS

2. **Homomorphic Encryption for Arithmetic of Approximate Numbers** by Cheon, Kim, Kim, and Song (CKKS). This is the foundational paper for the approximate arithmetic scheme used in our OpenFHE experiments.
   - Paper DOI: https://doi.org/10.1007/978-3-319-70694-8_15

We use these papers for different purposes: NEXUS provides the secure-inference context, while the CKKS paper provides the cryptographic foundation for approximate arithmetic on encrypted values. Our prototype is smaller than the systems described in the research papers, and we will clearly identify which parts we have implemented.

## Project Approach

### 1. Research and security understanding

We study:
- The privacy problem addressed by NEXUS.
- The meaning of non-interactive secure inference in the paper's setting.
- The role of homomorphic encryption.
- The CKKS scheme and approximate arithmetic.
- The threat model, security assumptions, and possible leakage.
- The difference between confidentiality and integrity of computation.

### 2. Plaintext AI baseline

The planned baseline is DistilBERT fine-tuned on SST-2 for positive/negative sentiment classification. The baseline will provide ordinary model predictions and measurements such as accuracy and inference time.

**Status:** Not marked complete until the model has been run and its results have been saved in the repository.

### 3. CKKS experiments

We use OpenFHE to explore:
- Encryption and decryption.
- Encrypted addition and multiplication.
- Encrypted vector operations.
- Small encrypted matrix computations.
- Numerical approximation error.
- Encryption, computation, and decryption time.

### 4. Secure-inference prototype

The intended workflow is:

1. The client prepares numerical input.
2. The client generates the required keys and encrypts supported values.
3. The client sends ciphertext and the required evaluation keys to the server.
4. The server performs only the selected supported computations on ciphertext.
5. The server returns ciphertext.
6. The client decrypts the result using its secret key.

The secret key is intended to remain on the client. The exact boundary between plaintext and encrypted operations will be documented. This workflow is a design goal until the complete client/server implementation has been tested.

### 5. Evaluation

We plan to evaluate the work using:
- Plaintext and decrypted numerical results.
- Numerical approximation error.
- Prediction agreement and model accuracy, if an AI-connected encrypted path is implemented.
- Encryption, homomorphic computation, and decryption time.
- Key-generation time where relevant.
- Ciphertext size, memory use, and communication overhead where measurable.
- CKKS parameter choices and their effect on precision and performance.
- Security assumptions, threat-model limitations, and metadata leakage.

## Connection to Provable Security

The project connects to provable security through the security definitions and assumptions underlying public-key homomorphic encryption.

- **IND-CPA security:** We study the indistinguishability experiment for chosen-plaintext attacks and what it means for an adversary without the secret key to be unable to distinguish encryptions of selected messages, under the scheme's assumptions.
- **RLWE assumption:** We study the Ring Learning With Errors problem as a mathematical hardness assumption used in the security analysis of lattice-based encryption schemes such as CKKS.
- **Correctness:** We examine whether decrypting a homomorphically evaluated ciphertext gives a value close to the intended plaintext computation. CKKS is approximate, so correctness includes numerical error.
- **Homomorphic evaluation:** We demonstrate that supported arithmetic operations can be evaluated on ciphertexts without decrypting them.
- **Security limitations:** Homomorphic encryption does not by itself prove that a server performed the requested computation correctly. It also does not automatically hide all metadata, such as message sizes or timing.

We do not claim to have developed a new security proof or independently proved CKKS secure. Our goal is to explain the relevant definitions, assumptions, and proof intuition from the literature and relate them to our implementation.

## Current Implementation and Results

### Environment

- Docker on an Apple Silicon MacBook.
- Ubuntu 24.04 container.
- x86-64 emulation for the OpenFHE Python package used in our experiments.
- Python virtual environment.
- OpenFHE successfully installed and imported.

Docker is being used as a local development environment. The project has **not** been deployed to AWS EC2. A remote cloud deployment may be considered as future work.

### Completed CKKS experiments

- CKKS encrypted addition.
- CKKS encrypted multiplication.
- Encrypted vector addition.
- Encrypted element-wise vector multiplication.
- Small encrypted 2×2 matrix multiplication.
- Initial scalar and matrix performance experiments.
- CSV output and experiment notes.

### Initial 2×2 matrix performance result

| Measurement | Result |
|---|---:|
| Plaintext computation | 0.19071 ms |
| Key generation (including evaluation-key generation) | 116.196 ms |
| Encryption | 350.523 ms |
| Encrypted computation | 315.652 ms |
| Decryption | 193.955 ms |
| Average numerical error | 1.578293051807 × 10⁻¹¹ |

The plaintext result was:

```text
[[19.0, 22.0],
 [43.0, 50.0]]
```

The decrypted encrypted result was approximately the same:

```text
[[19.0, 22.0],
 [43.0, 50.0]]
```

These are preliminary measurements from a very small 2×2 experiment and a single recorded run. They should not be treated as representative Transformer performance results. The experiment ran in an x86-64 emulated Docker container on an Apple Silicon MacBook.

## Current Project Status

### Completed

- [x] Selected NEXUS as the primary system paper.
- [x] Finalized the project title and scope.
- [x] Created the GitHub repository.
- [x] Divided the project into modules and assigned responsibilities.
- [x] Set up Docker and an Ubuntu development container.
- [x] Created a Python virtual environment.
- [x] Installed and successfully imported OpenFHE in the x86-64 emulated container.
- [x] Tested CKKS encrypted addition and multiplication.
- [x] Tested encrypted vector addition and element-wise multiplication.
- [x] Implemented a small encrypted 2×2 matrix multiplication.
- [x] Ran initial scalar and matrix performance experiments.
- [x] Saved initial CKKS results in CSV files.
- [x] Documented the initial CKKS experiments.

### In progress / to be completed

- [ ] Complete the detailed NEXUS paper review.
- [ ] Complete the CKKS literature notes.
- [ ] Write the provable-security analysis, including IND-CPA, RLWE, correctness, and proof intuition.
- [ ] Finalize the threat model and leakage discussion.
- [ ] Complete and save the DistilBERT/SST-2 plaintext baseline.
- [ ] Finalize and test the client/server protocol.
- [ ] Implement client-side encryption and client-side decryption in the integrated prototype.
- [ ] Implement and test server-side computation on ciphertext.
- [ ] Connect a selected HE-compatible operation to the AI component, if feasible.
- [ ] Run repeatable experiments and document the measurement setup.
- [ ] Complete the accuracy/security/performance discussion.
- [ ] Write the final report.
- [ ] Record the approximately 10-minute project video answering all five instructor questions.
- [ ] Upload the video to Google Drive and add its viewable link at the top of this README.

## Team Responsibilities

### Khushboo Pandey

- Repository and local development environment.
- Docker and OpenFHE setup.
- CKKS implementation and encrypted arithmetic experiments.
- CKKS performance measurements and experiment documentation.
- Client-side encryption/decryption and selected server-side workflow integration, jointly with Dhruv.
- Implementation and evaluation sections of the report and presentation.

### Dhruv

- NEXUS paper analysis and research notes.
- Threat model and security assumptions.
- Provable-security concepts and literature analysis, including review of definitions and proof intuition.
- DistilBERT/SST-2 plaintext baseline.
- Baseline accuracy and inference-time measurements.
- AI evaluation and related report sections.

### Shared work

- Agree on the precise prototype scope.
- Review the security model and implementation boundaries together.
- Integrate and test the selected secure-inference workflow.
- Compare results and discuss limitations.
- Prepare the final report and recorded presentation.

## Repository Structure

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

The structure above is the intended organization. A folder or file should only be treated as implemented once it has actually been added to the repository.

## Tools and Technologies

| Tool / technology | Purpose |
|---|---|
| Python | Main programming language |
| OpenFHE | Homomorphic encryption implementation |
| CKKS | Approximate homomorphic encryption scheme |
| Docker | Consistent local development environment |
| Ubuntu | Operating system inside the container |
| PyTorch | Machine-learning framework |
| Hugging Face Transformers | Transformer model and tokenizer |
| DistilBERT | Planned plaintext sentiment-classification baseline |
| SST-2 | Sentiment classification dataset |
| Jupyter Notebook | Experiments and analysis |
| Git and GitHub | Version control and collaboration |
| AWS EC2 | Optional future remote deployment; not part of the current local prototype |

## Challenges and Lessons Learned

One challenge was the difference between the Apple Silicon Mac's ARM64 architecture and the architecture supported by the OpenFHE Python package available in our environment. The initial import failed because the native package binary was incompatible with the ARM64 container.

We investigated the architecture mismatch and switched to an x86-64 Ubuntu Docker container using platform emulation. OpenFHE then installed and imported successfully. We also corrected an early matrix-multiplication experiment so that the encrypted calculation matched the expected 2×2 matrix result.

This experience helped us understand that cryptographic implementation work depends not only on the algorithm but also on native libraries, operating-system architecture, and reproducible environments.

## Scope and Limitations

- This is a research prototype, not a production-ready secure inference service.
- We do not claim to run the complete DistilBERT model on encrypted data.
- The completed matrix experiment demonstrates small CKKS arithmetic, not a full Transformer layer.
- CKKS provides approximate arithmetic; numerical error must be measured.
- The server should not receive the client's secret key.
- Homomorphic encryption alone does not guarantee server honesty, computation integrity, or verifiable results.
- Ciphertext sizes, timing, request patterns, and other metadata may still leak information.
- The first version focuses on protecting supported user-input computations and their encrypted outputs. Model-parameter privacy is outside the initial scope.
- Local Docker experiments are not the same as a cloud deployment.

## Final Deliverables

1. Research notes and literature review.
2. Threat model and provable-security analysis.
3. Plaintext AI baseline and documented results, if completed.
4. OpenFHE/CKKS implementation and experiment results.
5. A clearly scoped secure-inference prototype, with implemented and unimplemented operations identified.
6. Accuracy, numerical-error, security, and performance analysis.
7. Final written report.
8. Approximately 10-minute recorded video answering all five instructor questions.

## References

1. *NEXUS: Secure Transformer Inference Made Non-interactive.* https://www.ndss-symposium.org/ndss-paper/secure-transformer-inference-made-non-interactive/
2. NEXUS source repository. https://github.com/zju-abclab/NEXUS
3. Jung Hee Cheon, Andrey Kim, Miran Kim, and Yongsoo Song. *Homomorphic Encryption for Arithmetic of Approximate Numbers.* https://doi.org/10.1007/978-3-319-70694-8_15
4. OpenFHE development repository. https://github.com/openfheorg/openfhe-development
5. OpenFHE documentation. https://openfhe-development.readthedocs.io/
6. DistilBERT fine-tuned on SST-2 (planned baseline). https://huggingface.co/distilbert/distilbert-base-uncased-finetuned-sst-2-english
7. GLUE dataset. https://huggingface.co/datasets/nyu-mll/glue
