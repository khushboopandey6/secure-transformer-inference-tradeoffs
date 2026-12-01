# CKKS Experiment Notes

## 1. Objective

The goal of this experiment was to test homomorphic encryption
using the CKKS scheme with the OpenFHE Python library.

We tested encrypted addition, multiplication, and performance.

## 2. Environment

- Python: 3.12
- OpenFHE: 1.5.1
- Docker: Ubuntu 24.04
- Architecture: x86_64 (emulated on Apple Silicon)
- Scaling modulus size: 50
- Multiplicative depth: 2 for multiplication benchmark

## 3. Multiplication Experiment

We used two input values:

- Input A: 5.0
- Input B: 3.0
- Expected result: 15.0

The inputs were encrypted, multiplied without decryption,
and then decrypted by the client.

The experiment passed all 10 runs.

## 4. Performance Results

Average results from 10 runs:

| Operation | Average Time |
|---|---:|
| Encryption (two inputs) | 64.55 ms |
| Encrypted multiplication | 41.79 ms |
| Decryption | 47.02 ms |

Average numerical error: approximately 1.18e-11.

## 5. Observations

- OpenFHE encryption and decryption worked successfully.
- Encrypted multiplication produced the expected result.
- CKKS introduced a very small numerical approximation error.
- Performance varied between runs.

## 6. Limitations

- This experiment uses only two numerical inputs.
- It does not represent complete Transformer inference.
- Measurements were collected using an x86_64 Docker container
  running through emulation on Apple Silicon.
- Only 10 runs were performed.
- These measurements are preliminary and should not be
  treated as final performance benchmarks.

## 7. Next Steps

- Test encrypted vector operations.
- Explore matrix multiplication.
- Investigate CKKS parameter and precision trade-offs.
- Connect selected encrypted operations to the AI baseline.
