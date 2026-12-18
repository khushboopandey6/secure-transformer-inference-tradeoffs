# Module 6: Performance and Accuracy Evaluation

## 1. Objective

The goal of Module 6 is to evaluate the accuracy, performance, and overhead of our non-interactive secure transformer inference prototype.

We will compare normal plaintext classifier inference with CKKS-based encrypted classifier inference to understand the trade-offs between:

- Prediction accuracy
- Numerical precision
- Computation time
- Encryption and decryption overhead
- Memory usage
- Ciphertext communication size
- Security and computational cost

Our experiments use the DistilBERT classifier head with the SST-2 validation dataset containing 872 samples.

The encrypted implementation uses OpenFHE and the CKKS approximate homomorphic encryption scheme.

## 2. Project Scope

Our current prototype encrypts the 768-dimensional classifier input vector and performs the final linear classifier computation:

\[
Y = XW+b
\]

Where:

- X is the encrypted input vector.
- W is the plaintext classifier weight matrix.
- b is the plaintext classifier bias.
- Y is the encrypted output logits.

The client decrypts the returned logits and compares them with the plaintext results.

The transformer feature extraction and classifier weights remain in plaintext. This project does not implement fully encrypted DistilBERT inference.

## 3. Division of Work

### Part A: Khushboo — Homomorphic Encryption Performance Evaluation

Khushboo will focus on measuring the performance and computational overhead of the CKKS implementation.

Tasks:

1. **Encryption Time**
   - Measure the time required to encrypt the classifier input vectors.
   - Calculate average encryption time across all 872 samples.

2. **Homomorphic Evaluation Time**
   - Measure the server-side encrypted computation time.
   - Evaluate the encrypted multiplication, summation, and bias addition operations.

3. **Decryption Time**
   - Measure the time required by the client to decrypt the returned logits.
   - Calculate the average decryption time.

4. **Key Generation and Context Creation**
   - Record CKKS context creation time.
   - Record public and secret key generation time.
   - Record the CKKS ring dimension and other relevant parameters.

5. **Ciphertext Size**
   - Measure the input ciphertext size.
   - Measure the output ciphertext size.
   - Report the average size in bytes and MB.

6. **Memory Usage**
   - Measure memory consumption during encrypted inference.
   - Compare memory usage during different stages where possible.

7. **CKKS Parameter Evaluation**
   - Review the experiments from Module 4.
   - Compare available scaling modulus configurations.
   - Examine the effect of parameter choices on numerical accuracy and performance.
   - Record the ring dimension and multiplicative depth.

8. **Performance Analysis**
   - Organize timing and memory measurements.
   - Calculate encrypted inference overhead.
   - Prepare performance tables and graphs.

Expected outputs:

- `secure_inference_performance.csv`
- `secure_inference_performance_summary.csv`
- Memory measurement results
- Plaintext versus encrypted runtime comparison
- Performance graphs
- CKKS parameter comparison results

### Part B: Dhruv — Accuracy and Numerical Evaluation

Dhruv will focus on evaluating the prediction accuracy and numerical correctness of encrypted inference.

Tasks:

1. **Plaintext Baseline**
   - Record the plaintext classifier accuracy.
   - Use the original DistilBERT classifier results as the baseline.

2. **Encrypted Prediction Accuracy**
   - Evaluate the accuracy obtained from decrypted encrypted logits.
   - Compare encrypted predictions with the ground-truth labels.

3. **Prediction Agreement**
   - Compare plaintext and encrypted class predictions.
   - Calculate the percentage of predictions that match.

4. **Numerical Error**
   - Calculate Mean Absolute Error (MAE).
   - Calculate Maximum Absolute Error.
   - Compare plaintext logits with decrypted encrypted logits.

5. **Accuracy Analysis**
   - Determine whether CKKS approximation affects classification predictions.
   - Identify any differences between plaintext and encrypted predictions.

6. **Result Visualization**
   - Prepare accuracy comparison graphs.
   - Visualize numerical errors.
   - Summarize prediction agreement.

Expected outputs:

- Plaintext and encrypted accuracy comparison
- MAE and maximum error
- Prediction agreement results
- Numerical error graphs
- Updated `docs/module-5-evaluation.md` and Module 6 evaluation documentation

## 4. Shared Tasks — Khushboo and Dhruv

Both team members will work together on the following:

1. Combine the performance and accuracy results.
2. Compare plaintext and encrypted classifier inference.
3. Analyze the accuracy, security, and performance trade-offs.
4. Discuss the computational overhead introduced by CKKS.
5. Explain the impact of encryption, homomorphic evaluation, and decryption.
6. Document the limitations of the current prototype.
7. Prepare the final Module 6 evaluation report.

## 5. Existing Module 5 Results

The following results are already available and can be reused as the initial evaluation baseline.

| Metric | Existing Result |
|---|---:|
| Total samples | 872 |
| Plaintext accuracy | 91.06% |
| Encrypted accuracy | 91.06% |
| Prediction agreement | 100% |
| Mean Absolute Error | 1.84 × 10⁻¹² |
| Maximum Absolute Error | 8.27 × 10⁻¹² |
| CKKS ring dimension | 16384 |
| Average encryption time | 0.0637 seconds |
| Average server computation time | 0.8405 seconds |
| Average decryption time | 0.1177 seconds |
| Context creation time | 0.0836 seconds |
| Key generation time | 0.4393 seconds |
| Total inference loop time | 908.15 seconds |

These measurements were obtained from the existing Module 5 experiment. Additional experiments may be required for memory usage, plaintext runtime, and parameter comparisons.

## 6. Evaluation Metrics

We will use the following metrics.

### Accuracy

Compare the classification accuracy of plaintext and encrypted inference.

### Mean Absolute Error

\[
MAE=\frac{1}{N}\sum_{i=1}^{N}|Y_i-\hat{Y}_i|
\]

### Maximum Absolute Error

\[
E_{\max}=\max_i|Y_i-\hat{Y}_i|
\]

### Prediction Agreement

\[
Agreement=\frac{\text{Matching Predictions}}{N}\times100
\]

### Performance Overhead

\[
Overhead\ Ratio=
\frac{T_{\text{encrypted}}}{T_{\text{plaintext}}}
\]

\[
Overhead(\%)=
\left(\frac{T_{\text{encrypted}}}{T_{\text{plaintext}}}-1\right)\times100
\]

The timing comparison must use equivalent classifier-head computations and clearly identify which operations are included.

## 7. Folder Structure

We will keep Module 6 evaluation results separate from the original Module 5 implementation.

```text
experiments/
│
├── secure_inference/
│   ├── decrypted_logits.csv
│   ├── secure_inference_performance.csv
│   └── secure_inference_performance_summary.csv
│
└── module_6_evaluation/
    ├── memory_usage.csv
    ├── plaintext_performance.csv
    ├── parameter_comparison.csv
    └── evaluation_results.csv

docs/
├── module-5-evaluation.md
└── module-6-readme.md
```

Additional graphs and reports can be added as the experiments progress.

## 8. Limitations

The evaluation will consider the following limitations:

- Only the final classifier head is evaluated under CKKS encryption.
- DistilBERT tokenization and transformer feature extraction remain in plaintext.
- Classifier weights and bias are not encrypted.
- The current prototype uses a local Docker environment.
- The current separate-process serialization test demonstrates process separation using shared files, not communication between separate machines over a network.
- The prototype does not provide malicious-server integrity verification.
- Timing results depend on the hardware and software environment.

We will avoid claiming that the entire DistilBERT model is encrypted.

## 9. Final Deliverables

By the end of Module 6, we aim to have:

- Plaintext versus encrypted accuracy comparison.
- Numerical error analysis.
- Encryption, evaluation, and decryption performance measurements.
- Memory usage measurements.
- Ciphertext-size comparison.
- CKKS parameter evaluation.
- Performance overhead calculations.
- Graphs and result tables.
- Combined accuracy–security–performance trade-off analysis.

## 10. Completion Criteria

Module 6 will be considered complete when:

- Both plaintext and encrypted evaluation results are available.
- Accuracy and numerical errors are documented.
- Performance and memory measurements are collected.
- Relevant CKKS parameters are documented.
- The results are compared and analyzed.
- The limitations and trade-offs are clearly explained.
- The final evaluation documentation is reviewed by both team members.
