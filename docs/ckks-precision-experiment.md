# CKKS Precision Experiment

## Objective

In this experiment, I wanted to see how changing the CKKS
scaling modulus size affects the accuracy and running time
of encrypted matrix multiplication.

## Experiment Setup

- Encryption method: CKKS
- Library: OpenFHE
- Matrix size: 4x4
- Multiplicative depth: 2
- Scaling modulus sizes: 40, 50, and 55
- Number of runs: 5 for each size
- Total runs: 15
- New keys were created for every run.
- Each matrix number was encrypted separately.
- I compared the decrypted answers with the normal
  matrix multiplication results.
- All experiments were run inside Docker.

## Results

The following table shows the average results from five runs.

| Measurement | Size 40 | Size 50 | Size 55 |
|---|---:|---:|---:|
| Key generation (seconds) | 0.1119 | 0.1192 | 0.1200 |
| Encryption (seconds) | 1.5179 | 1.5644 | 1.5717 |
| Encrypted computation (seconds) | 2.6703 | 2.7699 | 2.6380 |
| Decryption (seconds) | 0.8390 | 0.8427 | 0.8470 |
| Average numerical error | 3.10e-08 | 2.37e-11 | 9.61e-13 |
| Mean of per-run maxima | 7.23e-08 | 5.25e-11 | 2.14e-12 |

For each scaling size, I took the largest absolute error in each run and averaged those five maxima.

## Standard Deviation

This table shows how much the results changed across the
five runs. A smaller value means the measurements were
closer to each other.

| Measurement | Size 40 | Size 50 | Size 55 |
|---|---:|---:|---:|
| Key generation (seconds) | 0.00563 | 0.00623 | 0.00275 |
| Encryption (seconds) | 0.10274 | 0.05534 | 0.04718 |
| Encrypted computation (seconds) | 0.07033 | 0.13200 | 0.07907 |
| Decryption (seconds) | 0.02746 | 0.01520 | 0.01703 |

## What I Observed

1. All 15 runs finished successfully.
2. Size 55 gave the smallest numerical error.
3. Size 50 also gave a much smaller error than size 40.
4. Encryption took slightly longer with sizes 50 and 55.
5. Key generation and decryption times were quite similar
   for all three settings.
6. Encrypted computation was fastest with size 55.
7. The running times changed a little between runs, so
   there is no clear pattern showing that a larger size
   always makes computation faster or slower.
8. The difference in numerical error between size 40
   and the other two sizes was much larger than the
   differences in running time.

## Conclusion

From this experiment, I found that increasing the scaling
modulus size from 40 to 55 gave more accurate results for
the 4x4 encrypted matrix multiplication.

Size 55 gave the lowest numerical error, while the running
times for all three settings were fairly close.

Based on these results, size 50 and size 55 gave better
numerical accuracy than size 40. However, this experiment
does not show that a larger scaling modulus always gives
better performance.

This experiment only compares numerical accuracy and
running time. It does not test or prove the security of
the encryption method.

## Limitations

- I tested only 4x4 matrices.
- I tested only three scaling modulus sizes.
- Each setting was tested five times.
- I encrypted every matrix number separately.
- The matrix multiplication code is a basic version and
  is not optimized for speed.
- The running times may be different on other computers
  or environments.

## Output Files

Raw results from all 15 runs:

experiments/he_results/ckks_precision_results.csv

Average results and standard deviations:

experiments/he_results/ckks_precision_summary.csv

Python code used for this experiment:

src/he/ckks_precision_experiment.py
