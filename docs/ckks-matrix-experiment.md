# CKKS Encrypted Matrix Multiplication

## 1. Objective

The goal was to implement a small matrix multiplication
experiment using CKKS homomorphic encryption and OpenFHE.

## 2. Input Matrices

Matrix A:

[[1, 2],
 [3, 4]]

Matrix B:

[[5, 6],
 [7, 8]]

## 3. Implementation

- Each matrix element was converted into a CKKS plaintext.
- Every element was encrypted using the public key.
- Matrix multiplication was performed using encrypted
  multiplication and addition.
- The final encrypted results were decrypted using the
  secret key.

## 4. Expected Result

[[19, 22],
 [43, 50]]

## 5. Actual Result

[[19, 22],
 [43, 50]]

The experiment passed successfully.

## 6. Observations

- Both input matrices were encrypted.
- Multiplication was performed on ciphertexts.
- Addition was performed on encrypted intermediate results.
- The decrypted output matched the expected matrix.

## 7. Limitations

- Only small 2x2 matrices were tested.
- Each matrix element was encrypted separately.
- This is not an optimized matrix multiplication implementation.
- It does not represent complete Transformer inference.
- Performance and scalability need further evaluation.

## 8. Next Steps

- Measure matrix multiplication performance.
- Test larger matrix sizes.
- Explore CKKS parameter and precision trade-offs.
- Investigate how encrypted matrix operations can support
  Transformer computations.
