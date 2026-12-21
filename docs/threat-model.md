# Threat Model

## 1. Introduction

This project studies how CKKS homomorphic encryption (HE), through OpenFHE, can protect a user's input while a server
computes a selected Transformer-related operation: the final linear layer `Y = XW + b` of DistilBERT on SST-2.

This document says who the parties are, what we protect, what the adversary can and cannot do, and what is out of
scope. It follows the threat model of the NEXUS paper (semi-honest, computationally bounded adversary; see
`paper-notes.md`, Section 7) but is **narrower**: we protect the client's input only, not the model.

## 2. Participants and assets

| Party | Role |
|---|---|
| Client | Owns the text and its numeric features; generates keys; encrypts; decrypts the result |
| Server | Computes two encrypted logits using the ciphertext, CKKS context, EvalSum keys, key tag, plaintext weights `W` and bias `b` |

| Asset | Owner | Protected from the server? | Notes |
|---|---|---|---|
| Input features `X` (and the original text) | Client | **Yes** (goal G1) | Encrypted before leaving the client |
| Secret key | Client | **Yes** (goal G2) | Must never be serialised or sent |
| Output logits `Y` | Client | **Yes** (goal G3) | Returned encrypted; only the client decrypts |
| Predicted label | Client | Yes | Derived by the client after decryption |
| Model weights `W` and bias `b` | Both parties in this test | **No** (non-goal) | The client supplies both in plaintext |
| EvalSum evaluation keys | Client | Shared | The only key material in the request |
| Public key and EvalMult evaluation key | Client | Kept locally | Generated on the client and omitted from the request |

## 3. Adversary model

- **Honest-but-curious (semi-honest) server.** It follows the protocol and returns the requested computation, but it records
  everything it sees and tries to learn about the client's input.
- **Computationally bounded.** Security holds against polynomial-time attackers under the RLWE hardness assumption,
  not against unbounded ones.
- **Passive.** It does not tamper with messages, inject chosen inputs, or deviate from the protocol.
- **Single server, no collusion** with the client's machine.
- The client machine and its secret key are trusted.

Compared with NEXUS: NEXUS also considers a semi-honest *client* trying to learn the model (Appendix D). We do not,
because model privacy is not one of our goals.

## 4. Security goals

- **G1: Input confidentiality.** The server cannot learn `X` from the ciphertexts. This is the IND-CPA-style
  guarantee of the encryption scheme.
- **G2: Key secrecy.** The secret key stays with the client. Only the EvalSum evaluation keys are transmitted as key material.
- **G3: Output confidentiality.** The server returns an encrypted result; only the client can read it.
- **G4: Approximate correctness.** The decrypted result is close to the plaintext `XW + b`. We measure the error. Correctness is
  not exact, because CKKS is approximate.

## 5. Non-goals and out of scope

- **Model privacy:** the weights are not hidden from anyone who sees the server. NEXUS does protect this; we do not.
- **Integrity / verifiable computation:** a malicious server could return a wrong ciphertext and the client could not
  tell.
- **Malicious or colluding adversaries**, denial of service, or compromised client devices.
- **Hiding metadata** such as input length, ciphertext size, timing, and request counts.
- **Side channels** in the library or hardware.
- **A new cryptographic proof.** Our experiments show correctness and cost; they do not prove CKKS secure.

## 6. What the server sees

The client generates the keys locally. In the separate-process test, it writes the encrypted input, CKKS context, EvalSum evaluation keys, key tag, plaintext classifier weights and bias to a temporary directory for the server. The public key, secret key and EvalMult evaluation key stay with the client. The server returns two encrypted logits for the client to decrypt.

The table describes the request and response in that test. The 872-sample benchmark runs in a single process.

| Item | Visible to server? | Comment |
|---|---|---|
| Plaintext input text / features | No | The text stays local and the client encrypts the feature vector |
| Ciphertexts | Yes | Computationally hide the message |
| EvalSum evaluation keys | Yes | Restored from `eval_sum_keys.bin` |
| Key tag | Yes | Identifier used to load the EvalSum keys |
| Public key and EvalMult evaluation key | **No** | Generated locally and excluded from the request |
| Classifier weights and bias | Yes | Read from `model_data.npz` in plaintext |
| CKKS context (ring size, depth, scale) | Yes | Public configuration |
| Number of ciphertexts and their sizes | Yes | Reveals the dimension of the data (for example 768 features) |
| Which operation is requested | Yes | The server performs it |
| Timing and number of requests | Yes | Possible activity/usage leakage |
| Secret key | **No** | Never sent |
| Decrypted output | **No** | Only the client decrypts |

## 7. Assumptions

- **A1.** RLWE is hard for the chosen parameters. CKKS security rests on this.
- **A2.** Parameters give at least 128-bit security. NEXUS takes its parameters from the HE Standard (ring degree 2^16, 1763-bit modulus).
  Recorded in the experiments: OpenFHE reports ring dimension 16384 and security level `HEStd_128_classic` (Section 14).
- **A3.** The OpenFHE implementation is correct and uses secure randomness.
- **A4.** The client protects its secret key and does not send it, or any decrypted result, back to the server.
- **A5.** The server is semi-honest.
- **A6.** The client derives EvalSum evaluation keys from the secret key. We assume that sharing these keys is safe.
  For RLWE-based FHE this needs a circular-security assumption on top of plain RLWE (see
  Alexandru, Al Badawi, Micciancio, Polyakov, *Application-Aware Approximate Homomorphic Encryption: Configuring FHE for
  Practical Use*, ePrint 2024/203, Sec. 3). We rely on this as an assumption and do not prove it.

## 8. Approximate-HE caveat (IND-CPA-D)

Li and Micciancio (EUROCRYPT 2021) showed that CKKS can be IND-CPA secure and still allow key recovery when an
attacker sees decryptions of honestly computed ciphertexts. The stronger notion is called IND-CPA-D.
In our workflow the server receives encrypted features and returns encrypted logits. Decrypted values stay with the client.
It would become relevant if decrypted results were ever returned to the server (for instance to "verify accuracy"),
which is why A4 says they stay with the client. Noise flooding (Li et al., CRYPTO 2022) is a known countermeasure if
decrypted results must be shared. OpenFHE implements noise flooding, and ePrint 2024/203 explains that its guarantees assume the computation run later
matches the one the parameters were estimated for.

## 9. Attack scenarios

| Scenario | What the attacker tries | Status in our prototype |
|---|---|---|
| Read the input from ciphertexts | Break RLWE encryption | Prevented under A1 and A2 |
| Steal the secret key | Obtain it from messages or storage | The one-sample request contains only EvalSum keys as key material. The full run uses one process. |
| Use evaluation keys to decrypt | Exploit key material the server holds | Believed safe under A6 |
| Wrong result | Return a bad ciphertext | **Not prevented** (no integrity) |
| Decryption-based key recovery | Observe decryptions of results | Avoided by keeping decryptions client-side (A4) |
| Metadata inference | Infer from sizes, timing, counts | **Not prevented**; documented as leakage |
| Weak parameters | Low ring dimension weakens security | Checked: ring dimension 16384, `HEStd_128_classic` (Section 14) |
| Model extraction by the client | Query many times to copy the model | Out of scope; the client learns the logits in our design |

## 10. Relationship to NEXUS

| | NEXUS | Our project |
|---|---|---|
| Adversary | Static semi-honest client **or** server | Honest-but-curious server only |
| Protects | Client input and server model | Client input only |
| Output the client sees | Label only (encrypted Argmax) | Logits, then label |
| Formal proof | Simulation-based, reduces to RLWE semantic security | None of our own; we cite the literature |
| Security parameters | 128-bit (HE Standard), ring degree 2^16 | OpenFHE `HEStd_128_classic`, ring dimension 16384 (2^14), depth 2 |

## 11. Connection to the course

- **Computational security:** the server is limited to polynomial time, and secrecy holds only for such attackers.
- **Reduction to a hardness assumption:** breaking CKKS confidentiality would imply solving RLWE; we rely on the literature for this.
- **IND-CPA:** the confidentiality goal G1 is exactly the idea of not being able to tell which of two chosen plaintexts was encrypted.
  The IND-CPA-D caveat above is the approximate-HE twist.
- **Correctness:** G4, measured as numerical error between plaintext and decrypted results.

## 12. Implementation checklist (for Module 5)

- [x] Secret key object exists only in the client process; never written to a file or message the server can read. (Checked in the one-sample separate-process test.)
- [x] The server module never imports or receives the secret key. `serialization_server.py` reads only the request files; `serialization_process_test.py` passes (max error 3.5e-12 in our run).
- [x] The request files contain the ciphertext, CKKS context, EvalSum evaluation keys, key tag, plaintext weights and bias. The public key and EvalMult key remain local.
- [x] Decrypted results stay on the client; comparison with plaintext happens client-side.
- [ ] Record ring dimension, security level, depth and scale in every results file. (Ring dimension is recorded in the Module 5 performance summary; security level, depth and scale are documented in Section 14.)
- [x] Log ciphertext sizes and request counts so we can describe the metadata leakage with numbers. (Input 1,049,681 bytes, output 1,575,486 bytes, 872 requests.)
- [x] Evaluate only the computation the CKKS parameters were chosen for (one linear layer, depth 2); do not reuse the same context for different circuits.

## 13. Informal simulation argument for our setting

This is a **sketch in the style of NEXUS Appendix D, not a proof.** It states what we claim about a semi-honest server and
which assumptions it needs.

- **Server's real view** includes the CKKS context, EvalSum evaluation keys, key tag, plaintext weights and bias,
  and the encryption of the client's feature vector `X`. The server also observes the two encrypted logits it computes.
- **Allowed leakage L:** the dimensions of the data (for example 768 features), the parameters, and the number and timing of requests (Section 6).
- **Simulator Sim_S** uses the model and L to generate a matching context and fresh keys. It constructs the same request
  with the EvalSum keys, their tag, the model and an encryption of a zero vector shaped like `X`. It computes the two
  encrypted logits from that request. The simulated request also omits the public, secret and EvalMult keys.
- **Why the views are indistinguishable:** the only difference is the content of one ciphertext, so telling them apart would break
  IND-CPA security of CKKS (reducing to RLWE, assumption A1), provided the evaluation keys do not help the attacker (assumption A6).
- **Not covered:** the output stays encrypted and is decrypted only by the client (A4), so decryption-based attacks (Section 8)
  are outside this argument. Integrity, model privacy and metadata hiding are non-goals (Section 5).

## 14. CKKS configuration used in the experiments

OpenFHE reported the following for the tested configurations, and both values are recorded in the raw and summary CSV
result files:

| Setting | Value |
|---|---|
| Ring dimension | 16384 (`GetRingDimension()` on the generated CryptoContext) |
| Security level | `HEStd_128_classic` (`GetSecurityLevel()` on the CKKS parameters) |
| Multiplicative depth | 2 |
| Scaling modulus size | 50 for the scalar, matrix performance and matrix scaling experiments; 40, 50 and 55 for the precision experiment |

The security level is the parameter selection that OpenFHE uses and reports. It is not an independent measurement or
proof, and this project does not independently prove the security of CKKS or of the complete application.

## 15. Limitations

The threat model is deliberately small. It does not cover a malicious server, model privacy, metadata hiding, side
channels, or the full DistilBERT pipeline. It says what a *semi-honest server cannot learn about the input*, and nothing
beyond that.
