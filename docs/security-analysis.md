# Security Analysis

## 1. Introduction

In this project, we are exploring how Homomorphic Encryption (HE) can be used to protect user data during machine learning inference.

Normally, when a user sends data to a server, the server needs to access the original data to perform the required computation. This can be a privacy concern, especially when the input contains personal information.

To study this problem, we are using CKKS encryption through the OpenFHE library. CKKS allows certain mathematical operations to be performed directly on encrypted numerical data.

Our goal is to understand how this approach affects privacy, accuracy, and performance.

## 2. How CKKS Helps Protect Data

CKKS is a type of Homomorphic Encryption scheme. It allows a server to perform supported calculations without first decrypting the input.

The separate-process classifier test follows these steps.

1. The client prepares the numerical input.
2. The client encrypts the input using CKKS.
3. The client writes the encrypted features and the request files described in Section 3.
4. The server performs supported calculations on the encrypted data.
5. The server returns the encrypted result.
6. The client decrypts the result using its secret key.

The important point is that the server does not need the original input or the secret key to perform these supported calculations.

CKKS uses approximate numerical calculations. Because of this, the decrypted result may be slightly different from the original plaintext calculation.

We study this difference in our experiments by comparing plaintext and encrypted results.

## 3. Secret Key Management

The client generates the keys locally. In the separate-process test, it writes the encrypted input, CKKS context, EvalSum evaluation keys, key tag, plaintext classifier weights and bias to a temporary directory for the server. The public key, secret key and EvalMult evaluation key stay with the client. The server returns two encrypted logits for the client to decrypt.

We tested this exchange on sample 0. In the 872-sample evaluation, the client calls the server function within the same process.

## 4. Connection to Provable Security

In our cryptography course, we studied how encryption schemes are analyzed using security definitions and assumptions.

One important concept is IND-CPA security. In simple words, it means that an attacker should not be able to learn which of two possible messages was encrypted just by looking at the ciphertext.

This idea is related to the privacy goal of our project because the server should not be able to directly learn the client's original input from the encrypted data.

However, our project does not prove the security of CKKS. We are using an existing implementation from OpenFHE and studying its behavior in a small prototype.

The security of CKKS depends on its underlying mathematical assumptions and the way the scheme is implemented and configured.

Our experiments mainly check numerical correctness and performance. They are not a proof of cryptographic security.

## 5. What Security Does Not Guarantee

Homomorphic Encryption helps protect the input data, but it does not solve every security problem.

For example, it does not automatically guarantee that the server performs the correct computation.

A server could return an incorrect result. Our current prototype does not include a separate method to verify that the server performed every operation correctly.

There can also be information leakage through metadata.

For example, the server may observe:

- How much encrypted data is sent.
- How many requests are made.
- How long each computation takes.
- When the client sends requests.

This information does not directly reveal the original input, but it can still provide some information about the user's activity.

## 6. Security and Accuracy Trade-off

CKKS performs approximate calculations on encrypted numbers.

The scaling modulus size and other encryption parameters can affect the numerical accuracy and computational cost.

In our experiments, we tested different scaling modulus sizes and compared the decrypted results with plaintext results.

We observed that the numerical error changed across the tested configurations. The computation and encryption times also had some differences.

These experiments help us understand the accuracy and performance trade-offs. However, a lower numerical error does not automatically mean stronger cryptographic security.

## 7. Current Security Limitations

There are some limitations in our current implementation:

- We are using a small prototype rather than a complete secure Transformer system.
- We tested numerical and matrix operations and the final linear classifier layer.
- We do not claim that the full DistilBERT model runs on encrypted data.
- We do not include protection against a malicious server that intentionally changes the result.
- We do not provide a formal proof of CKKS security.
- Some information, such as request size and timing, may still be visible to the server.

These limitations are important when understanding what our project actually demonstrates.

## 8. Conclusion

Through this project, we are studying how CKKS can help protect user inputs during selected machine learning computations.

The client keeps the secret key, while the server works with encrypted data and returns an encrypted result.

Our experiments help us compare numerical accuracy and computational overhead. They also help us understand the limitations of using Homomorphic Encryption in machine learning.

The main takeaway is that CKKS can provide a way to compute on encrypted data, but privacy, accuracy, and performance need to be considered together.
