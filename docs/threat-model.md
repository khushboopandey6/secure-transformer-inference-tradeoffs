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
| Server | Holds the model weights `W`, `b`; receives ciphertexts and public/evaluation keys; computes on ciphertext |

| Asset | Owner | Protected from the server? | Notes |
|---|---|---|---|
| Input features `X` (and the original text) | Client | **Yes** (goal G1) | Encrypted before leaving the client |
| Secret key | Client | **Yes** (goal G2) | Must never be serialised or sent |
| Output logits `Y` | Client | **Yes** (goal G3) | Returned encrypted; only the client decrypts |
| Predicted label | Client | Yes | Derived by the client after decryption |
| Model weights `W`, `b` | Server | **No** (non-goal) | The server uses them in plaintext; the client may learn about them |
| Public key and evaluation keys | Client | Not secret | Shared with the server so it can compute |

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
- **G2: Key secrecy.** The secret key stays on the client; only the public key and evaluation keys (multiplication, rotation)
  are sent.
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

| Item | Visible to server? | Comment |
|---|---|---|
| Plaintext input text / features | No | Encrypted by the client |
| Ciphertexts | Yes | Computationally hide the message |
| Public key, evaluation keys | Yes | Needed to compute; not secret |
| CKKS parameters (ring size, depth, scale) | Yes | Public configuration |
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
- **A6.** Evaluation keys (relinearisation and rotation keys) are derived from the secret key and given to the server. They are
  treated as safe to share. For RLWE-based FHE this needs a circular-security assumption on top of plain RLWE (see
  Alexandru, Al Badawi, Micciancio, Polyakov, *Application-Aware Approximate Homomorphic Encryption: Configuring FHE for
  Practical Use*, ePrint 2024/203, Sec. 3). We rely on this as an assumption and do not prove it.

## 8. Approximate-HE caveat (IND-CPA-D)

Li and Micciancio (EUROCRYPT 2021) showed that CKKS can be IND-CPA secure and still allow key recovery when an
attacker sees decryptions of honestly computed ciphertexts. The stronger notion is called IND-CPA-D.
In our workflow the server only ever sees ciphertexts and never a decrypted value, so this attack does not obviously apply.
It would become relevant if decrypted results were ever returned to the server (for instance to "verify accuracy"),
which is why A4 says they stay with the client. Noise flooding (Li et al., CRYPTO 2022) is a known countermeasure if
decrypted results must be shared. OpenFHE implements noise flooding, and ePrint 2024/203 explains that its guarantees assume the computation run later
matches the one the parameters were estimated for.

## 9. Attack scenarios

| Scenario | What the attacker tries | Status in our prototype |
|---|---|---|
| Read the input from ciphertexts | Break RLWE encryption | Prevented under A1 and A2 |
| Steal the secret key | Obtain it from messages or storage | Not sent: in the separate-process test the server receives only the context, encrypted input, evaluation keys and weights (one sample, `serialization_process_test.py`); the main run is still in one process |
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
- [x] Only ciphertext, context and evaluation keys (plus the plaintext weights and bias the server already owns) are serialised and sent; the public key is not needed by the server.
- [x] Decrypted results stay on the client; comparison with plaintext happens client-side.
- [ ] Record ring dimension, security level, depth and scale in every results file. (Ring dimension is recorded in the Module 5 performance summary; security level, depth and scale are documented in Section 14.)
- [x] Log ciphertext sizes and request counts so we can describe the metadata leakage with numbers. (Input 1,049,681 bytes, output 1,575,486 bytes, 872 requests.)
- [x] Evaluate only the computation the CKKS parameters were chosen for (one linear layer, depth 2); do not reuse the same context for different circuits.

## 13. Informal simulation argument for our setting

This is a **sketch in the style of NEXUS Appendix D, not a proof.** It states what we claim about a semi-honest server and
which assumptions it needs.

- **Server's real view:** the public key, the evaluation keys (multiplication and rotation), the CKKS parameters, and the
  ciphertext(s) encrypting the client's feature vector `X`. It also sees the ciphertexts it computes itself, which are a function of these.
- **Allowed leakage L:** the dimensions of the data (for example 768 features), the parameters, and the number and timing of requests (Section 6).
- **Simulator Sim_S**, given only the model and L: generates its own fresh keys, outputs the public key and evaluation keys,
  and outputs an encryption of the zero vector of the same shape in place of `Enc(X)`.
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
