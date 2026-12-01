# CKKS Vector Operations Experiment

## 1. Objective

The goal was to test CKKS homomorphic encryption with vectors
using the OpenFHE Python library.

## 2. Input Vectors

Vector A: [1.0, 2.0, 3.0, 4.0]

Vector B: [5.0, 6.0, 7.0, 8.0]

## 3. Operations

We encrypted both vectors and performed two operations:

- Element-wise encrypted addition
- Element-wise encrypted multiplication

The inputs were not decrypted before computation.

## 4. Results

| Operation | Expected Result | Actual Result |
|---|---|---|
| Addition | [6, 8, 10, 12] | [6, 8, 10, 12] |
| Multiplication | [5, 12, 21, 32] | [5, 12, 21, 32] |

Both operations produced the expected results.

## 5. Observations

- CKKS successfully processed packed encrypted vectors.
- Addition and multiplication worked without decrypting the inputs.
- The client decrypted the results after computation.
- CKKS uses approximate arithmetic, so small numerical errors may occur.

## 6. Limitations

- This experiment tests element-wise vector operations only.
- It does not implement matrix multiplication.
- It does not represent complete Transformer inference.
- The experiment uses small vectors and is a preliminary prototype.

## 7. Next Steps

- Explore encrypted matrix multiplication.
- Measure performance for different vector sizes.
- Investigate how these operations relate to Transformer computations.
