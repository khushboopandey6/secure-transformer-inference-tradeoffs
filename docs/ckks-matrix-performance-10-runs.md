# CKKS Matrix Performance Evaluation (10 Runs)

## Objective

Evaluate the performance and numerical accuracy of
CKKS-based encrypted 2x2 matrix multiplication using OpenFHE.

## Experimental Setup

- Homomorphic encryption: CKKS
- Library: OpenFHE
- Matrix dimensions: 2x2
- Number of experiments: 10
- Multiplicative depth: 2
- Scaling modulus size: 50 bits

## Results

| Metric | Average |
|---|---:|
| Plaintext computation | 0.02103 ms |
| Key generation | 108.49 ms |
| Encryption | 355.40 ms |
| Encrypted computation | 305.22 ms |
| Decryption | 191.98 ms |

Average numerical error: 1.8554e-11

## Observation

The decrypted encrypted-computation result was very
close to the plaintext matrix multiplication result.

The experiment also shows that CKKS introduces
computational overhead compared with plaintext
computation.

These measurements are preliminary and specific to
this implementation and environment.

## Output Files

- experiments/he_results/ckks_matrix_performance.csv
- experiments/he_results/ckks_matrix_performance_summary.csv
