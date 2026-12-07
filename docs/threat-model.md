# Threat Model

## 1. Introduction

In this project, we are looking at how Homomorphic Encryption (HE) can help protect user data during machine learning inference.

Normally, when a user sends input to a server for prediction, the server needs to access the input data to perform the computation. This can create a privacy concern because the input may contain information that the user does not want to share.

Our project explores a different approach using CKKS encryption. The main idea is that the client encrypts the input before sending it to the server. The server performs supported operations on the encrypted data and sends the encrypted result back to the client.

The client then decrypts the result using its secret key.

## 2. System Participants

There are two main participants in our system.

### Client

The client is the user who wants to get a prediction or result from the server.

The client is responsible for:

- Preparing the input data.
- Generating the encryption keys.
- Encrypting the input before sending it.
- Keeping the secret key private.
- Decrypting the result received from the server.

### Server

The server receives encrypted data from the client.

The server is responsible for:

- Receiving encrypted inputs and the required public and evaluation keys.
- Performing supported computations on encrypted data.
- Sending the encrypted result back to the client.

The server does not receive the client's secret key.

## 3. What Are We Trying to Protect?

The main thing we want to protect is the user's original input data.

For example, if a user sends text for sentiment classification, we do not want the server to directly see the original input values.

We also want to keep the secret key private because it is used by the client to decrypt the results.

## 4. Possible Attacker

For this project, we assume that the server may be honest but curious.

This means the server follows the expected steps of the protocol, but it may still try to learn information from the data it receives.

For example, the server may look at the encrypted inputs and other information available during the computation.

We assume that the server does not have access to the client's secret key.

## 5. Security Goals

Our main security goals are:

- Keep the original input private from the server.
- Make sure the secret key stays with the client.
- Allow the server to perform supported operations without decrypting the input.
- Return the encrypted result so that only the client can decrypt it.

We use CKKS to explore these goals with encrypted numerical data.

## 6. Assumptions

For our initial prototype, we make the following assumptions:

- The client generates and safely stores its secret key.
- The secret key is never sent to the server.
- The server receives encrypted inputs and the keys needed for supported computations.
- The server follows the protocol but may try to learn information from the data it receives.
- The OpenFHE library correctly performs the encryption and decryption operations used in our experiments.

These assumptions help us keep the project scope manageable.

## 7. Limitations

Encryption does not hide everything.

Even if the server cannot directly read the encrypted input, it may still observe some information, such as:

- The size of encrypted data.
- The number of requests.
- The time taken for computations.
- The communication pattern between the client and server.

Also, our current project does not focus on a malicious server that intentionally changes the computation or sends an incorrect result.

CKKS encryption helps protect data privacy, but it does not automatically guarantee that the server performed the computation correctly.

Another limitation is that our current experiments focus on selected numerical and matrix operations. We are not claiming to run a complete DistilBERT model on encrypted data.

## 8. Summary

The main goal of our threat model is to understand what information should remain private and what the server can see during encrypted inference.

We use a client-server setup where the client keeps the secret key and the server works with encrypted data.

This gives us a starting point to study the privacy and performance trade-offs of using CKKS for secure machine learning inference.
