# CKKS Matrix Performance Comparison

## 1. Objective

Compare normal plaintext matrix multiplication with
CKKS encrypted matrix multiplication using OpenFHE.

## 2. Experiment Setup

- Matrix size: 2x2
- Encryption scheme: CKKS
- Library: OpenFHE
- Multiplicative depth: 2
- Scaling modulus size: 50
- Environment: Ubuntu 24.04 Docker, x86_64 emulation on Apple Silicon

## 3. Performance Results

| Measurement | Time |
|---|---:|
| Plaintext computation | 0.19071 ms |
| Key generation | 116.196 ms |
| Encryption | 350.523 ms |
| Encrypted computation | 315.652 ms |
| Decryption | 193.955 ms |

Note: Key generation includes EvalMultKeyGen.
Encryption covers all eight matrix elements.
Decryption covers all four output elements.

## 4. Accuracy Results

Expected result:

[[19, 22],
 [43, 50]]

Decrypted result:

[[18.999999999994344, 21.999999999985413],
 [43.00000000003186, 50.00000000001103]]

Average numerical error: 1.578293051807e-11.

## 5. Observations

- Plaintext multiplication was much faster for this small example.
- CKKS successfully performed encrypted matrix computations.
- The decrypted output was very close to the expected result.
- Encryption and decryption add computational overhead.

## 6. Limitations

- Only one benchmark run was performed.
- Only 2x2 matrices were tested.
- The benchmark uses an emulated x86_64 Docker environment.
- Results are preliminary and are not final performance measurements.
- The implementation encrypts each matrix element separately.

## 7. Next Steps

- Repeat the benchmark multiple times.
- Test larger matrix sizes.
- Compare different CKKS parameter settings.
- Investigate accuracy, security, and performance trade-offs.
