# Protocol Design

## 1. Introduction

In this project, we are building a small prototype to understand how encrypted data can be used during machine learning inference.

We are using CKKS encryption through the OpenFHE library.

The main idea is to allow a server to perform selected calculations on encrypted numerical data without directly seeing the original input.

Our system has two main parts: the client and the server.

## 2. System Overview

The client is responsible for preparing and encrypting the input data. The server receives the encrypted data and performs the supported calculations.

After the computation, the server sends the encrypted result back to the client.

The client then decrypts the result using its secret key.

The basic workflow is:

1. Client prepares the input.
2. Client generates the encryption keys.
3. Client encrypts the input.
4. Client sends the ciphertext and required evaluation keys to the server.
5. Server performs calculations on the encrypted data.
6. Server sends the encrypted result back.
7. Client decrypts the result.

## 3. Client Side

The client handles the private information and encryption keys.

The main responsibilities of the client are:

- Prepare the numerical input.
- Create the CKKS encryption context.
- Generate the public key and secret key.
- Generate the evaluation keys needed for supported operations.
- Encrypt the input values.
- Send the ciphertext and required public and evaluation keys to the server.
- Receive the encrypted result.
- Decrypt the result using the secret key.

The secret key stays with the client and is never shared with the server.

For our current experiments, the input can be a small vector or matrix of numerical values.

## 4. Server Side

The server receives the encrypted input from the client.

It also receives the public and evaluation keys required for the supported calculations.

The server performs operations directly on the ciphertext.

For example, in our current experiments, we have tested encrypted addition and multiplication. We have also tested matrix multiplication using CKKS operations.

The server does not decrypt the input before performing these operations.

After the calculation is complete, the server returns the encrypted result to the client.

## 5. Decryption and Result Comparison

After receiving the encrypted result, the client uses its secret key to decrypt it.

The decrypted result can then be compared with the result from the same calculation performed on normal, unencrypted data.

This comparison helps us understand how much numerical error is introduced by CKKS.

We also measure the time taken for different stages, such as:

- Key generation.
- Encryption.
- Encrypted computation.
- Decryption.

These measurements help us study the performance cost of using encryption.

## 6. Example Workflow

For a simple example, suppose the client wants to calculate the addition of two values:

A = 5

B = 3

In normal computation, the result is:

5 + 3 = 8

In our encrypted workflow:

1. The client encrypts 5 and 3.
2. The server receives both encrypted values.
3. The server performs encrypted addition.
4. The server returns the encrypted result.
5. The client decrypts the result and gets a value approximately equal to 8.

The result may have a very small numerical difference because CKKS uses approximate calculations.

## 7. Security Considerations

There are some important points in this workflow:

- The original numerical input is encrypted before it is sent to the server.
- The secret key stays with the client.
- The server performs only the supported encrypted operations.
- The server returns the result in encrypted form.
- Only the client decrypts the returned result.

However, this workflow does not automatically prove that the server performed the calculation correctly.

Our current prototype focuses on data privacy and does not include a separate verification method for server computations.

The server may also observe information such as ciphertext size, request timing, and the number of requests.

## 8. Current Implementation Scope

At this stage, our implementation focuses on understanding CKKS through small numerical experiments.

We have tested:

- Encrypted addition.
- Encrypted multiplication.
- Vector operations.
- Small matrix multiplication.
- Performance measurements.
- Numerical error with different scaling modulus sizes.

These experiments are a starting point for our client-server prototype.

We plan to use the results from these experiments when extending the workflow to selected Transformer-related operations.

We are not claiming that a complete DistilBERT model is already running on encrypted data.

## 9. Conclusion

This protocol describes how the client and server communicate during encrypted computation.

The client protects its input by encrypting it before sending it to the server. The server performs supported calculations on the encrypted data and returns the result without decrypting it.

The client finally decrypts the result using its secret key.

This design gives us a basic starting point for studying secure machine learning inference using CKKS.
