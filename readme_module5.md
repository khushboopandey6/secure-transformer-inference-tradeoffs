 # Module 5: Secure Inference Prototype

**Project:** Evaluating the Accuracy–Security–Performance Trade-offs in Non-Interactive Secure Transformer Inference

**Technology:** Python, OpenFHE, CKKS Homomorphic Encryption, DistilBERT

---

## 1. Module Overview

The goal of Module 5 is to build a prototype of secure inference using CKKS homomorphic encryption.

We want to demonstrate how a client can encrypt input data and send it to a server. The server performs a computation directly on the encrypted data without decrypting it. The server then returns the encrypted result, and the client decrypts it.

We will use the DistilBERT classifier-head data prepared in Module 3.

### What are we implementing?

In Module 3, we prepared the following data:

| Variable | Shape | Description |
|---|---|---|
| `X` | `(872, 768)` | Input feature vectors |
| `W` | `(768, 2)` | Classifier weights |
| `b` | `(2,)` | Classifier bias |
| `Y_plain` | `(872, 2)` | Plaintext classifier logits |
| `labels` | `(872,)` | Actual sentiment labels |

The classifier performs the following operation:

\[
Y = XW + b
\]

In Module 5, we want to perform this operation using CKKS encryption:

\[
Enc(Y) = Enc(X)W + b
\]

**Important:** We are encrypting and evaluating the final classifier-head linear operation. We are not running the complete DistilBERT model over encrypted data. Earlier DistilBERT feature extraction is performed in plaintext.

---

## 2. Complete Workflow

The workflow has two main parts:

1. CKKS encrypted inference implementation — Khushboo.
2. Plaintext comparison and evaluation — Dhruv.

### Client-server workflow

```text
              MODULE 3 DATA
                    |
             Input features X
             Classifier W and b
                    |
                    v
             CLIENT (Khushboo)
                    |
             1. Load input X
                    |
             2. Generate CKKS keys
                    |
             3. Encrypt input X
                    |
                    | Encrypted input
                    | Public/evaluation keys
                    v
                  SERVER
               (Khushboo)
                    |
             4. Receive ciphertext
                    |
             5. Perform encrypted
                linear computation
                    |
              Enc(X) * W + b
                    |
             6. Return ciphertext
                    |
                    v
             CLIENT (Khushboo)
                    |
             7. Decrypt the result
                    |
             8. Save decrypted logits
                    |
                    v
             decrypted_logits.csv
                    |
                    v
              DHruv's Evaluation
                    |
             9. Compare with Y_plain
                    |
             10. Calculate numerical error
                    |
             11. Compare predictions
                    |
             12. Calculate accuracy
                    |
                    v
                FINAL RESULTS
```

### Step-by-step explanation

1. The client loads the input feature vector from the Module 3 dataset.
2. The client generates the CKKS keys.
3. The client encrypts the input vector.
4. The client sends the ciphertext and required public/evaluation keys to the server.
5. The server performs the linear-layer computation using encrypted input and plaintext model weights and bias.
6. The server returns the encrypted result.
7. The client decrypts the result using its secret key.
8. The client saves the decrypted logits in a CSV file.
9. Dhruv compares the decrypted logits with the original plaintext logits.
10. Dhruv calculates numerical errors, prediction agreement, and classification accuracy.

---

# 3. Work Division

Khushboo and Dhruv will work independently on separate parts of Module 5.

Each person owns different files and responsibilities. We will connect our work through GitHub.

## Part A: Khushboo — CKKS Implementation

**Main responsibility:** Implement the encrypted inference workflow using OpenFHE and CKKS.

Khushboo is responsible for the actual encryption, server computation, and decryption.

### Task 1: Load the Module 3 data

Existing file:

```text
dhruv-modules/experiments/ai_results/classifier_head_data.npz
```

The file contains:

```text
X        (872, 768)
W        (768, 2)
b        (2,)
Y_plain  (872, 2)
labels   (872,)
```

Khushboo will use:

- `X` for encrypted input.
- `W` for classifier computation.
- `b` for classifier computation.

`Y_plain` and `labels` are reference data for Dhruv's evaluation.

The client can load the NPZ file locally. The server must not load the complete NPZ file because it also contains private input features and evaluation data.

### Task 2: Implement the client

File:

```text
src/secure_inference/client.py
```

Responsibilities:

- Load input features.
- Create the CKKS context.
- Generate the required keys.
- Keep the secret key on the client.
- Encrypt the input vector.
- Send ciphertext and required evaluation keys to the server.
- Receive encrypted output.
- Decrypt the result.
- Save decrypted logits.

The secret key must never be sent to the server.

### Task 3: Implement the server

File:

```text
src/secure_inference/server.py
```

Responsibilities:

- Receive encrypted input.
- Receive required public/evaluation keys.
- Access plaintext classifier weights and bias.
- Perform the encrypted linear-layer computation.
- Return encrypted output.

The server must not receive:

- Plaintext input vector `X`.
- Client's secret key.
- Plaintext logits `Y_plain`.
- Actual sentiment labels.

The weights `W` and bias `b` remain plaintext in this prototype. Protecting model parameters is outside our current scope.

### Task 4: Implement the encrypted linear layer

Target operation:

\[
Enc(Y) = Enc(X)W + b
\]

The input contains 768 features and the classifier produces two logits.

A packed CKKS implementation may require:

- CKKS packing.
- Ciphertext rotations.
- Summation of rotated values.
- Multiplication by plaintext weights.
- Addition of bias.
- Appropriate management of CKKS levels, scaling, and noise.

The Module 4 scalar and matrix experiments provide the foundation, but they do not automatically implement this classifier-sized operation.

### Task 5: Test one sample

First, Khushboo should test the workflow using one input vector.

```text
Load one input
      |
Generate CKKS keys
      |
Encrypt input
      |
Send ciphertext to server
      |
Perform encrypted computation
      |
Return encrypted output
      |
Decrypt output
      |
Check numerical result
```

After one sample works, test a larger subset and then all 872 samples if performance allows.

### Task 6: Measure performance

Khushboo will measure:

| Metric | Description |
|---|---|
| Key generation time | Time needed to generate CKKS keys |
| Encryption time | Time needed to encrypt input |
| Server computation time | Time needed for encrypted computation |
| Decryption time | Time needed to decrypt output |
| Total secure inference time | Overall measured workflow time |
| Ciphertext size | Size of encrypted input and output, if practical |

### Task 7: Save decrypted results

Output file:

```text
experiments/secure_inference/decrypted_logits.csv
```

Expected CSV format:

```csv
sample_index,logit_0,logit_1
0,0.12345,-0.23456
1,0.45678,-0.56789
2,0.34567,-0.12345
```

Requirements:

- One row per sample.
- Preserve the original sample ordering.
- Keep the original Module 3 sample index.
- Save decrypted logits only after client-side decryption.

Performance output:

```text
experiments/secure_inference/secure_inference_performance.csv
```

### Khushboo's deliverables

```text
src/
└── secure_inference/
    ├── client.py
    ├── server.py
    └── protocol.py

experiments/
└── secure_inference/
    ├── decrypted_logits.csv
    └── secure_inference_performance.csv
```

`protocol.py` can contain shared CKKS configuration and helper functions if needed.

### Khushboo's checklist

- [ ] Understand Module 3 input data.
- [ ] Create `src/secure_inference/`.
- [ ] Implement `client.py`.
- [ ] Implement `server.py`.
- [ ] Generate CKKS keys.
- [ ] Keep the secret key on the client.
- [ ] Encrypt one 768-dimensional input vector.
- [ ] Implement packed CKKS linear-layer computation.
- [ ] Return encrypted output from the server.
- [ ] Decrypt the returned output.
- [ ] Test one sample successfully.
- [ ] Run a larger subset or all 872 samples.
- [ ] Save decrypted logits in CSV format.
- [ ] Measure performance.
- [ ] Document CKKS configuration and limitations.
- [ ] Push implementation to GitHub.

---

## Part B: Dhruv — Plaintext Comparison and Evaluation

**Main responsibility:** Validate the encrypted inference results against the Module 3 plaintext baseline.

Dhruv does not need to implement CKKS encryption or the encrypted server computation.

He will prepare the comparison and evaluation code independently.

### Task 1: Review Module 3 baseline

Existing file:

```text
dhruv-modules/experiments/ai_results/classifier_head_data.npz
```

Dhruv will use:

- `Y_plain` as the original plaintext logits.
- `labels` as the actual sentiment labels.

These values will be used as reference data for Module 5.

### Task 2: Prepare the comparison script

File:

```text
dhruv-modules/src/plaintext/compare_secure_results.py
```

The script should:

1. Load `Y_plain` and `labels` from the NPZ file.
2. Load Khushboo's decrypted logits CSV.
3. Match samples using `sample_index`.
4. Check sample ordering and row counts.
5. Compare plaintext and decrypted logits.
6. Calculate numerical error.
7. Compare predicted classes.
8. Calculate classification accuracy.
9. Save comparison results.

Dhruv can prepare and test the script before Khushboo finishes the CKKS implementation.

For initial testing, he can create a dummy CSV with the agreed format.

### Task 3: Calculate numerical error

CKKS uses approximate arithmetic, so decrypted results may not be exactly equal to plaintext results.

We need to measure the numerical difference.

**Mean Absolute Error (MAE)**

\[
MAE = \frac{1}{N}\sum_{i=1}^{N}|Y_{plain,i}-Y_{decrypted,i}|
\]

This measures the average numerical difference.

**Maximum Absolute Error**

\[
MaxError = \max_i |Y_{plain,i}-Y_{decrypted,i}|
\]

This measures the largest numerical difference.

Dhruv will calculate both metrics.

### Task 4: Compare predictions

The classifier produces two logits:

```text
logit_0
logit_1
```

The predicted class is the index of the larger logit.

Example:

```text
Plaintext logits: [2.5, -1.2]
Decrypted logits: [2.499, -1.199]
```

Both predict class 0.

Dhruv will compare:

- Plaintext predicted class.
- Decrypted predicted class.
- Whether both predictions match.

This gives us prediction agreement.

### Task 5: Calculate classification accuracy

Dhruv will compare the predictions against the actual SST-2 labels.

We want to answer:

- What is the plaintext baseline accuracy?
- What is the accuracy using decrypted CKKS outputs?
- Did encrypted computation change any predictions?
- How much numerical error was introduced?

### Task 6: Generate comparison results

Output file:

```text
dhruv-modules/experiments/ai_results/module5_comparison.csv
```

Dhruv can also create graphs showing:

- Plaintext versus decrypted logits.
- Numerical error distribution.
- Prediction agreement.
- Plaintext versus decrypted classification accuracy.

### Task 7: Write evaluation documentation

File:

```text
dhruv-modules/docs/module-5-evaluation.md
```

The document should include:

1. Dataset and input information.
2. Plaintext and decrypted output comparison.
3. Mean absolute error.
4. Maximum absolute error.
5. Prediction agreement.
6. Classification accuracy.
7. Main observations.
8. Experimental limitations.

### Dhruv's deliverables

```text
dhruv-modules/
├── src/
│   └── plaintext/
│       └── compare_secure_results.py
│
├── experiments/
│   └── ai_results/
│       └── module5_comparison.csv
│
└── docs/
    └── module-5-evaluation.md
```

### Dhruv's checklist

- [ ] Review Module 3 plaintext baseline.
- [ ] Understand `Y_plain` and `labels`.
- [ ] Prepare `compare_secure_results.py`.
- [ ] Follow the agreed CSV format.
- [ ] Test with dummy data.
- [ ] Load decrypted logits when available.
- [ ] Match samples using `sample_index`.
- [ ] Calculate mean absolute error.
- [ ] Calculate maximum absolute error.
- [ ] Compare predicted classes.
- [ ] Calculate prediction agreement.
- [ ] Calculate classification accuracy.
- [ ] Generate comparison CSV.
- [ ] Create graphs if useful.
- [ ] Write Module 5 evaluation documentation.
- [ ] Push evaluation work to GitHub.

---

# 4. Shared Input and Output Format

This is the main agreement between Khushboo and Dhruv.

Both people must follow the same file format so the two implementations can connect without unnecessary changes.

### Existing Module 3 input file

```text
dhruv-modules/experiments/ai_results/classifier_head_data.npz
```

Expected arrays:

| Array | Shape | Used by |
|---|---:|---|
| `X` | `(872, 768)` | Khushboo |
| `W` | `(768, 2)` | Khushboo |
| `b` | `(2,)` | Khushboo |
| `Y_plain` | `(872, 2)` | Dhruv |
| `labels` | `(872,)` | Dhruv |

### Output file generated by Khushboo

```text
experiments/secure_inference/decrypted_logits.csv
```

Expected format:

```csv
sample_index,logit_0,logit_1
0,0.12345,-0.23456
1,0.45678,-0.56789
2,0.34567,-0.12345
```

### How Dhruv uses the output

For each sample:

1. Find the corresponding row in `Y_plain`.
2. Compare both logits.
3. Calculate numerical error.
4. Compare predicted classes.
5. Compare the prediction with the actual label.

**Important:** Preserve original sample indices, especially when running only a subset of the 872 samples.

The decrypted CSV should be created by the client after decryption. The server should not receive the plaintext output or reference labels.

---

# 5. How We Will Work Remotely

Khushboo and Dhruv can work independently.

We do not need to work on the same computer or at the same time.

### Khushboo's workflow

1. Work on `src/secure_inference/`.
2. Implement and test CKKS encryption and computation.
3. Test one input first.
4. Save decrypted logits and performance results.
5. Commit and push the changes to GitHub.

### Dhruv's workflow

1. Work on `dhruv-modules/src/plaintext/compare_secure_results.py`.
2. Use the agreed CSV format.
3. Test with dummy data.
4. Prepare comparison metrics and graphs.
5. Write the evaluation documentation.
6. Commit and push the changes to GitHub.

### Integration workflow

1. Both push their individual work.
2. Both pull the latest changes.
3. Khushboo provides the decrypted logits CSV.
4. Dhruv runs the comparison script.
5. Both review the results.
6. Fix any integration issues.
7. Update the final Module 5 documentation.

**Important:** Each person should own their assigned files. Avoid editing the same files simultaneously.

---

# 6. Security Scope and Limitations

Our primary threat model is an **honest-but-curious server**.

This means the server follows the protocol correctly but may try to learn information from the data it receives.

### What we want to demonstrate

- The client encrypts input before sending it.
- The server performs computation on encrypted input.
- The server does not receive the secret key.
- The client decrypts the returned output.

### What is not included

- Full DistilBERT inference over ciphertext.
- Protection of model weights and bias.
- Protection against a malicious server returning incorrect results.
- A new cryptographic scheme.
- An independent formal proof of CKKS security.

Ciphertext sizes, request counts, timing, and communication patterns may still reveal metadata.

### Connection to our cryptography course

We will discuss:

- Computational security.
- Hardness assumptions.
- IND-CPA confidentiality.
- Homomorphic encryption.
- Correctness of encrypted computation.
- CKKS approximate arithmetic.

Our experiments evaluate functionality, numerical accuracy, and performance. They do not independently prove the cryptographic security of CKKS.

---

# 7. Final Module 5 Deliverables

| Deliverable | Responsible person |
|---|---|
| CKKS client | Khushboo |
| CKKS server | Khushboo |
| Key generation and encryption | Khushboo |
| Encrypted linear-layer computation | Khushboo |
| Client-side decryption | Khushboo |
| Decrypted logits CSV | Khushboo |
| Performance measurements | Khushboo |
| Plaintext comparison script | Dhruv |
| Numerical error calculation | Dhruv |
| Prediction agreement | Dhruv |
| Classification accuracy | Dhruv |
| Comparison CSV and graphs | Dhruv |
| Evaluation documentation | Dhruv |
| Final integration and review | Both |

---

# 8. Definition of Done

Module 5 will be complete when:

### Implementation

- [ ] Client generates CKKS keys.
- [ ] Client encrypts the input vector.
- [ ] Secret key remains on the client.
- [ ] Server receives encrypted input.
- [ ] Server performs the selected encrypted linear-layer computation.
- [ ] Server returns encrypted output.
- [ ] Client successfully decrypts the output.
- [ ] Workflow is tested on at least one sample.
- [ ] A larger dataset or documented subset is evaluated.

### Evaluation

- [ ] Decrypted logits are saved in CSV format.
- [ ] Plaintext and decrypted outputs are compared.
- [ ] Mean absolute error is reported.
- [ ] Maximum absolute error is reported.
- [ ] Prediction agreement is reported.
- [ ] Classification accuracy is reported.
- [ ] Performance measurements are documented.

### Documentation and GitHub

- [ ] Khushboo pushes the implementation.
- [ ] Dhruv pushes the evaluation code.
- [ ] Both review the final results.
- [ ] Security assumptions and limitations are documented.
- [ ] Module 5 evaluation documentation is complete.

---

# 9. Final Agreement

**Khushboo:** Responsible for making encrypted inference work using OpenFHE and CKKS.

**Dhruv:** Responsible for comparing the decrypted results with the plaintext baseline and evaluating numerical accuracy and prediction performance.

Both people can complete their assigned tasks independently and connect their work through the agreed `decrypted_logits.csv` file.

The main objective is to demonstrate a working CKKS client-server inference prototype and evaluate its accuracy, security assumptions, performance, and limitations honestly.
