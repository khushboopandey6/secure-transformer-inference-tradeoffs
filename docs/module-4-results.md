# Module 4: CKKS and OpenFHE Experiments

## 1. What I Worked On

For this part of the project, I used OpenFHE and the CKKS
encryption method to test encrypted calculations.

I started with simple addition and multiplication. After
that, I tested vectors and matrices. I also measured how
long encryption, encrypted calculations, and decryption
take.

The main goal was to understand how encrypted calculations
compare with normal calculations and how changing the CKKS
settings affects the results.

## 2. Experiments Completed

I completed the following experiments:

1. CKKS addition and multiplication
2. CKKS vector addition and multiplication
3. CKKS matrix multiplication
4. Matrix performance comparison
5. Matrix size comparison
6. CKKS precision comparison

The Python programs are stored in `src/he/`, and the
experiment results are stored in `experiments/he_results/`.

## 3. Matrix Performance Comparison

I first tested 2x2 matrix multiplication using normal
calculations and CKKS encrypted calculations.

The experiment was repeated 10 times.

| Measurement | Average time (seconds) |
|---|---:|
| Normal matrix calculation | 0.000021 |
| Key generation | 0.108491 |
| Encryption | 0.355401 |
| Encrypted calculation | 0.305224 |
| Decryption | 0.191981 |

The average numerical error was approximately
1.86e-11.

The normal calculation was much faster. The encrypted
calculation also required time for key generation,
encryption, and decryption.

## 4. Matrix Size Comparison

Next, I tested 4x4 and 8x8 matrix multiplication.

| Measurement | 4x4 matrix | 8x8 matrix |
|---|---:|---:|
| Key generation (seconds) | 0.1161 | 0.1161 |
| Normal calculation (seconds) | 0.000177 | 0.000263 |
| Encryption (seconds) | 1.4420 | 5.8681 |
| Encrypted calculation (seconds) | 2.6206 | 29.0476 |
| Decryption (seconds) | 0.8158 | 5.0921 |
| Average numerical error | 3.43e-11 | 8.03e-11 |

The key generation time is the same because keys were
generated once and reused for both matrix sizes.

The 8x8 experiment took considerably longer than the
4x4 experiment, especially during encrypted calculation.

The numerical errors were still small in both cases.

## 5. CKKS Precision Comparison

I also tested three scaling modulus sizes: 40, 50, and 55.

Each setting was tested five times using 4x4 matrices.
New keys were generated for every run.

| Measurement | Size 40 | Size 50 | Size 55 |
|---|---:|---:|---:|
| Key generation (seconds) | 0.1119 | 0.1192 | 0.1200 |
| Encryption (seconds) | 1.5179 | 1.5644 | 1.5717 |
| Encrypted calculation (seconds) | 2.6703 | 2.7699 | 2.6380 |
| Decryption (seconds) | 0.8390 | 0.8427 | 0.8470 |
| Average numerical error | 3.10e-08 | 2.37e-11 | 9.61e-13 |

Size 55 gave the smallest numerical error in these tests.
Size 50 also gave much more accurate results than size 40.

The running times were fairly close, and there was no
consistent pattern showing that a larger setting always
made the calculations faster or slower.

## 6. Main Observations

From these experiments, I observed the following:

1. CKKS can perform the addition and multiplication
   operations tested in this prototype without first
   decrypting the input values.

2. The decrypted vector and matrix results were close
   to the normal calculation results.

3. Encrypted calculations took much longer than normal
   calculations in my tests.

4. Increasing the matrix size from 4x4 to 8x8 increased
   the time needed for encryption, calculation, and
   decryption.

5. Changing the scaling modulus size affected numerical
   accuracy.

6. Size 55 gave the smallest numerical error among the
   three settings tested.

## 7. Limitations

There are some limitations to this work:

- I tested basic mathematical operations and matrix
  multiplication, not a complete Transformer model.
- Each matrix element was encrypted separately.
- The matrix multiplication implementation is a basic
  version and is not optimized.
- Only a few matrix sizes and CKKS settings were tested.
- The experiments were run in a Docker environment
  using x86-64 emulation on an Apple Silicon Mac.
- The results may be different on other hardware.
- The experiments measure calculation accuracy and
  running time. They do not prove cryptographic security.

## 8. Connection to Our Project

These experiments helped me understand how CKKS works
for numerical calculations and what extra time is needed
when calculations are performed on encrypted values.

This is useful for our project because we want to study
the accuracy and performance differences between normal
and encrypted computation.

These tests are an initial step toward our secure
inference prototype. They do not mean that a complete
DistilBERT model can already run on encrypted data.

## 9. Files and Results

Python programs:

- `src/he/ckks_demo.py`
- `src/he/ckks_multiplication.py`
- `src/he/ckks_performance.py`
- `src/he/ckks_vector.py`
- `src/he/ckks_matrix.py`
- `src/he/ckks_matrix_performance.py`
- `src/he/ckks_matrix_scaling.py`
- `src/he/ckks_precision_experiment.py`

Experiment results:

- `experiments/he_results/ckks_results.csv`
- `experiments/he_results/ckks_matrix_performance.csv`
- `experiments/he_results/ckks_matrix_performance_summary.csv`
- `experiments/he_results/ckks_matrix_scaling.csv`
- `experiments/he_results/ckks_precision_results.csv`
- `experiments/he_results/ckks_precision_summary.csv`

Detailed experiment notes are available in the `docs/`
folder.

## 10. CKKS Configuration and Security Level

I also checked the CKKS configuration used in the experiments.

OpenFHE generated the following configuration values:

| Configuration | Observed value |
|---|---|
| Ring dimension | 16384 |
| Security level | HEStd_128_classic |
| Multiplicative depth | 2 |
| Scaling modulus size | 40, 50, or 55, depending on the experiment |

The scalar performance, matrix performance, and matrix scaling experiments used a scaling modulus size of 50. The precision experiment tested sizes 40, 50, and 55.

I retrieved the ring dimension from the generated CryptoContext using `GetRingDimension()` and the security level from the CKKS parameters using `GetSecurityLevel()`.

I also recorded both values in the raw and summary CSV result files.

The security level is the OpenFHE configuration selection for these experiments. Recording it does not mean that our project independently proves the security of CKKS or the complete application.
