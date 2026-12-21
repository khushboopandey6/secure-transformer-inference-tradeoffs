# NEXUS Paper Notes (Module 1)

**Paper:** *Secure Transformer Inference Made Non-interactive* (NEXUS)
**Authors:** Jiawen Zhang, Xinpeng Yang, Lipeng He, Kejia Chen, Wen-jie Lu, Yinghao Wang, Xiaoyang Hou, Jian Liu, Kui Ren, Xiaohu Yang (Zhejiang University; University of Waterloo)
**Venue:** NDSS 2025 (DOI 10.14722/ndss.2025.230868). Earlier version: ePrint 2024/136. Code: github.com/zju-abclab/NEXUS
**Version used for these notes:** the NDSS 2025 camera-ready PDF. Numbers differ from the ePrint version, so always quote this one.

> Draft status: this was prepared from the paper text with AI assistance. Page and section numbers
> point to where each claim comes from. Appendix D (Section 7.1) was checked against the paper by Dhruv, and
> all figures are from the NDSS 2025 version. Rewrite anything you cannot explain in your own words before submitting.

---

## 1. Summary

NEXUS is presented as the first **non-interactive** protocol for secure Transformer inference. The client
encrypts its input with RNS-CKKS and sends it once; the server runs the whole model on ciphertext and sends back an
encrypted answer. The client never has to stay online for many rounds. The paper's new building blocks are
(1) a matrix multiplication that packs ciphertexts densely (compression/decompression) and amortises cost
over many inputs, (2) "SIMD slot folding", which gives cheap sums and maxima across slots, and (3) a secure
Argmax that needs about log m comparisons instead of m. On BERT-base (128 tokens) it needs about 164 MB of
communication, and about 857 s on CPU or 37 s on GPU (Table IV, Fig. 9).

## 2. Problem and motivation (p. 1-2)

- Secure inference is a two-party setting: the server holds the model, the client holds the input. The server should
  learn nothing about the input; the client should learn nothing about the model beyond the result.
- Earlier Transformer protocols (Iron, BOLT, BumbleBee) are **interactive**, built on two-party computation. BOLT is
  reported at roughly 60 GB of traffic and over 10,000 rounds for one inference. That is slow on a WAN, expensive,
  and keeps the client busy while it waits.
- Earlier non-interactive FHE protocols only covered CNNs. Transformers add two difficulties:
  1. **Big matrix-matrix products** (not just matrix-vector), so ciphertext slots get wasted and costs grow.
  2. **Argmax over a huge label set** (30,522 for BERT, 128,256 for Llama-3-8B). The previous FHE Argmax (Phoenix)
     costs O(m) comparisons.
- Why only output the label? Releasing full probability vectors helps membership-inference attacks, so the paper
  outputs just the winning class (p. 2, Sec. IV-A).

## 3. Architecture

### 3.1 Roles and workflow

| Step | Who | What |
|---|---|---|
| Offline (once per model) | S then C | S sends compressed encryptions of the weights under **S's** key; C decompresses, mixes in a random mask, re-encrypts under **C's** key and returns it (Sec. III-C, App. B) |
| Online | C | Encrypts / masks the input and sends it, one message |
| Online | S | Runs every layer homomorphically: MatMul, Softmax, LayerNorm, GELU, bootstrapping, Argmax |
| Online | C | Receives the encrypted selection vector and decrypts it |

The paper argues the offline phase does not break the "non-interactive" claim because the online phase is a single
round (p. 6). Note this is a nuance: there is a one-time preprocessing exchange.

### 3.2 One Transformer layer, as evaluated (Fig. 2, Fig. 7, Table IV)

Attention: Q/K/V MatMul -> QK^T MatMul -> Softmax -> (.)V MatMul -> output MatMul -> *bootstrap* -> LayerNorm -> *bootstrap*.
Feed-forward: MatMul (768 to 3072) -> GELU -> MatMul (3072 to 768) -> *bootstrap* -> LayerNorm -> *bootstrap*.
After the last layer: Argmax.

Per-operation cost for BERT-base, 128 tokens (Table IV; the rows add up to the totals):

| Operation | CPU (s) | GPU (s) |
|---|---:|---:|
| All MatMuls (6 rows, incl. attention) | 65 + 14 + 9 + 2 + 48 + 8 = 146 | 2.68 + 0.54 + 0.36 + 0.06 + 1.71 + 0.20 = 5.55 |
| Softmax | 47 | 1.15 |
| GELU | 44 | 3.35 |
| LayerNorm (2 rows) | 32 | 2.02 |
| Bootstrapping (4 rows) | 534 | 22.16 |
| Argmax | 54 | 2.48 |
| **Total** | **857** | **37.34** |

Bootstrapping is about 62.3% of CPU time (p. 12). Placing it where the data is smallest matters: GELU works on
12 ciphertexts, but after the following MatMul the data fits in 3, so bootstrap after the MatMul (Sec. V, Fig. 7).

### 3.3 FHE parameters (p. 10)

| Parameter | Value |
|---|---|
| Scheme | RNS-CKKS (leveled) |
| Polynomial degree N' | 2^16, giving N = 2^15 = 32,768 SIMD slots |
| Ciphertext modulus | 1763 bits, chosen for 128-bit security following the HE Standard |
| Total depth L / bootstrapping depth K | 35 / 14, so 21 levels left for real work |
| Primes | q0 about 2^60, others about 2^50 (scale about 2^50) |
| Libraries | Microsoft SEAL (CPU), FHE-MP-CNN (bootstrapping), HEXL, Phantom (GPU) |

## 4. Key techniques

### 4.1 Ciphertext compression and decompression (Sec. III-B)
The client needs to feed the server many ciphertexts that each hold N copies of one value. Instead it puts
N' values into the coefficients of **one polynomial** and encrypts that once. The server then splits it back into
N' ciphertexts using the "substitution" (automorphism) operation, in log N' rounds and about 2N' substitutions,
following SealPIR's decompression idea. Appendix A proves correctness; Theorem 1 shows that a polynomial with only
a constant term is exactly a SIMD encryption of N identical values.

### 4.2 Offline-online batch MatMul (Sec. III-C, Table II)
The same weight matrix W is multiplied with many different inputs, so setup cost is amortised over t inputs.
The client chooses a random mask U in the offline phase. Online it sends A - U (a one-time-pad-style masked
input) and the server computes (A - U)W + Enc_C(UW) = Enc_C(AW). Table II's example (m=256, n=768, k=64, t=256)
needs 5 ciphertexts and 384 key-switches. BOLT needs 52 ciphertexts for the same key-switch count, and
BumbleBee needs 52 ciphertexts and 1,536 key-switches.

### 4.3 SIMD slot folding: QuickSum and QuickMax (Sec. IV-A, Alg. 3)
To apply an associative function f (sum, max) across all slots, a tree of rotations by 1, 2, 4, ... slots needs only
log n rotations instead of n - 1. Used for Softmax denominators, LayerNorm statistics and the maximum in Argmax.

### 4.4 Secure Argmax (Sec. IV-A, Alg. 2)
Find the maximum with QuickMax, subtract it from every logit, and apply an approximate sign function. Entries that
equal the max end up as 1, all others as 0 (the selection vector). Cost: (log m + 1) sign evaluations and rotations,
versus m for Phoenix.

### 4.5 Approximate sign function (Sec. II-D)
Comparisons use a composite polynomial approximation of sign: two polynomials f and g of degree 9, each applied twice,
with alpha = 20. It only works for inputs in [-1, 1], so values are normalised first. Its error is about 2^-alpha
plus noise terms, roughly 3.9e-7 (p. 12).

### 4.6 Other non-linear functions (Sec. IV-B)
- **GELU:** piecewise polynomial with breakpoints at -4, -1.95 and 3; sign evaluations select the segment. Average
  error under 1e-4 on [-8, 8].
- **Softmax:** exp(x) approximated as (1 + x/2^r)^(2^r) with r = 8, then Goldschmidt division. The row maximum is
  treated as a constant for speed (it does not change the softmax result).
- **LayerNorm:** rewritten so that only sums and an inverse square root are needed; inverse sqrt via Newton iteration.

## 5. Results (Sec. VI)

| Metric (BERT-base, 128 tokens) | Value |
|---|---|
| Communication | 164 MB |
| CPU runtime / GPU runtime | 857 s / 37.34 s (Table IV) |
| Bandwidth reduction vs Iron / BOLT / BumbleBee | 1737.5x / 368.6x / 53.7x (Sec. VI-D) |
| CPU speed-up vs Iron / BOLT / BumbleBee | up to 14.8x / 3.6x / 1.8x |
| GPU speed-up | 42.3x, as reported by the paper (abstract and Sec. I-A) |
| Cost per output token (AWS pricing used by the paper) | about $0.36 CPU, about $0.05 GPU (Fig. 1, Fig. 9) |

Bandwidth figures are taken from the body of the paper (Sec. VI-D).

Accuracy (Table V), plaintext vs NEXUS:

| Model | Dataset | Plaintext | NEXUS |
|---|---|---:|---:|
| BERT-base | SST-2 | 92.36% | 92.11% |
| BERT-base | RTE | 70.04% | 69.88% |
| BERT-base | QNLI | 90.30% | 89.90% |
| Llama-3-8B | SST-2 | 94.94% | 94.46% |

Setup: 32 CPU threads, four A100 GPUs, LAN and four WAN settings; no ML optimisations or fine-tuning (p. 10).
Note the paper uses SST-2 too, which is why our SST-2 choice is a sensible link back to it.

## 6. Error analysis and trade-offs (Sec. VI-E, Table VI)

| Source | Error bound |
|---|---:|
| Encode + encrypt | 6.73e-8 |
| Rescaling | 7.01e-9 |
| Key-switching | 3.46e-8 |
| Bootstrapping | 4.32e-5 (the largest) |

- Argmax error is about 6.9e-4 for NEXUS versus 1.2e-2 for Phoenix, because NEXUS chains fewer operations (log m vs m).
- Compared with two-party-computation protocols: those lose precision from fixed-point rounding (about 2^-12 for GELU),
  while NEXUS's CKKS noise is smaller.
- Accuracy vs latency is governed mainly by the polynomial used to approximate sin(x) inside bootstrapping: lower
  degree is faster but less accurate (Fig. 11).

**Link to our RQ1/RQ2:** the paper's error numbers are analytical bounds for a 2^16 ring and 2^50 scale. Our measured
errors (about 1e-11 to 1e-8, depending on scale size) come from different parameters and measurement methods, so do
not compare the numbers directly. What we can compare is the *shape* of the trade-off: bigger scale, smaller error.

## 7. Security assumptions and threat model (summary; details in `threat-model.md`)

- **Adversary:** static, semi-honest (honest-but-curious), computationally bounded. It corrupts either the server
  (tries to learn the client's input) or the client (tries to learn the model weights). Formal model and proof are
  in Appendix D; the definition is adopted from Delphi (p. 17).
- **Definition 1:** correctness (output equals M(A)) plus simulation-based privacy: a simulator can reproduce the
  corrupted client's view from (A, output) and the corrupted server's view from M alone.
- **Matrix multiplication proof (Theorem 3):** the client's view only holds ciphertexts, which a simulator replaces with
  encryptions of zero; the server's view holds masked inputs that look uniformly random thanks to the mask U. Security
  therefore reduces to **semantic security of RLWE encryption**.
- **Whole-protocol proof:** short. It argues the rest follows because only HE ciphertexts are exchanged.
- **Concrete parameters:** 128-bit security from the HE Standard tables.
- **Not mentioned in the text I read:** IND-CPA or IND-CPA-D by name, key management details, malicious servers,
  metadata/size leakage, or what the client does with the decrypted label.

### 7.1 Appendix D walkthrough (p. 16-17)

**Simulation paradigm.** A protocol is private against a corrupted party if everything that party sees (its input,
its randomness and every message it receives, together called its *view*) could be generated by a **simulator that is
not given the other party's secret**. If no efficient test can tell the real view from the simulated one, the real view
leaks nothing beyond what the simulator was given. NEXUS takes this style of definition from Delphi (ref. [44]).

| Corrupted party | Simulator is given | What it must reproduce |
|---|---|---|
| Client (wants the model) | Its input A and the output | The client's view |
| Server (wants the input) | Only the model M | The server's view |

**Definition 1** has two parts: *correctness* (the output is M(A); with CKKS this means approximately) and the
*privacy* condition above for each corrupted party.

**Theorem 3 (offline-online matrix multiplication)** is the only part with a detailed proof.

*Corrupted client.* Its view contains only ciphertexts of the weights under the **server's** key. The simulator outputs
encryptions of zero. Telling them apart from the real ones would break the semantic security of RLWE encryption.

*Corrupted server.* Its view has three pieces; the simulator handles each:

| Piece of the server's view | How the simulator reproduces it | Why it is indistinguishable |
|---|---|---|
| Doubly encrypted ciphertexts Enc_C(Enc_S(v)) | Recomputes them with its own freshly sampled mask in place of the client's | Semantic security of the encryption under the client's key |
| Masked input A - U | Outputs random polynomials | U is a uniformly random one-time pad in the ring, so A - U is uniformly random whatever A is |
| Encrypted output Enc_C(A.W) | Receives it and forwards it | It is the real value |

**Whole-protocol proof.** It is only a few lines: replace each function by its secure implementation; correctness follows
from the algorithms, and privacy follows because only HE ciphertexts are exchanged. Everything after the matrix
multiplication (Softmax, GELU, LayerNorm, Argmax, bootstrapping) runs entirely on ciphertexts under the client's key,
which is why no further messages need simulating. This is a sketch rather than a full hybrid argument.

**Points to be critical about (our observations, not the paper's claims):**
- Semi-honest only. In the offline step the server removes its own key layer from ciphertexts the client supplies
  (App. B); that is harmless for a semi-honest client but would need care against a malicious one.
- "Correct" is approximate under CKKS.
- The proof appeals to RLWE semantic security only and does not mention IND-CPA-D. In their protocol the server never sees
  decrypted values, so this probably does not matter, but the paper does not say so.
- The one-time-pad step is information-theoretic if U is truly uniform in the ring; the paper's wording does not stress this.

## 8. Homomorphic encryption concepts to review

- **RLWE / ring LWE:** the hardness assumption behind CKKS. Ciphertexts hide the message under noisy polynomial equations.
- **CKKS:** supports approximate arithmetic on real/complex numbers; every operation adds a little noise.
- **SIMD slots:** one ciphertext holds a vector of N = N'/2 values; operations are element-wise.
- **Rotation / automorphism ("substitution"):** moves values between slots. Needs a key-switch and rotation keys.
- **Rescaling and levels:** each multiplication consumes a level; a leveled scheme has a fixed depth budget L.
- **Bootstrapping:** refreshes a nearly exhausted ciphertext, but is very expensive. NEXUS spends over 60% of its time here.
- **Keys:** CKKS supports public, secret and evaluation keys, including relinearisation and rotation keys. In our separate-process classifier test, only the EvalSum evaluation keys go to the server.
- **Semantic security / IND-CPA:** an attacker cannot tell which of two chosen messages was encrypted.

## 9. CKKS security literature (to read and cite)

Starting points, in suggested reading order:
1. Cheon, Kim, Kim, Song. *Homomorphic encryption for arithmetic of approximate numbers.* ASIACRYPT 2017 (the CKKS paper; NEXUS ref. [13]).
2. Cheon, Han, Kim, Kim, Song. *A full RNS variant of approximate homomorphic encryption.* SAC 2018 (NEXUS ref. [12]).
3. Albrecht et al. *Homomorphic Encryption Security Standard* (NEXUS ref. [6]; where the 128-bit parameter choices come from).
4. Li, Micciancio. *On the security of homomorphic encryption on approximate numbers.* EUROCRYPT 2021, ePrint 2020/1533.
   Shows that CKKS can satisfy IND-CPA and still leak its secret key to a passive attacker who sees decryptions of
   honestly computed results; proposes the stronger notion **IND-CPA-D**.
5. Li, Micciancio, Schultz, Sorrell. *Securing approximate homomorphic encryption using differential privacy.* CRYPTO 2022,
   ePrint 2022/816. Adding enough Gaussian noise to decrypted outputs gives IND-CPA-D security, at a cost in precision.
6. Cheon, Choe, Passelegue, Stehle, Suvanto. *Attacks against the IND-CPA-D security of exact FHE schemes.* ACM CCS 2024,
   ePrint 2024/127. Shows IND-CPA-D concerns are not unique to approximate schemes.
7. Lyubashevsky, Peikert, Regev. *On ideal lattices and learning with errors over rings.* EUROCRYPT 2010, LNCS 6110, pp. 1-23 (full version: ePrint 2012/230). The original ring-LWE paper, which gives the hardness assumption that CKKS security rests on.

**Why IND-CPA-D matters for us:** in NEXUS and in our design the server never sees decrypted values, so the scenario of
that attack does not obviously apply. It would apply if a decrypted result ever flowed back to the server. We should
state this as an assumption (see `threat-model.md`).

## 10. Limitations of NEXUS

Stated or visible in the paper:
- Very expensive: hundreds of seconds on a 32-thread CPU, and a GPU is needed for practical speed (Table IV).
- Bootstrapping dominates cost and is the main source of error (Sec. VI-E).
- Non-linear functions use polynomial approximations valid on fixed ranges (for example GELU on [-8, 8], sign on [-1, 1]).
- Only semi-honest security is analysed.
- Offline preprocessing is needed once per model.

My observations (flag as our analysis, not claims from the paper):
- Server-side correctness is not verified; a malicious server could return a wrong ciphertext.
- Metadata (message sizes, timing, number of requests) is not discussed.
- The client can learn the model's output label for every query, which could in principle be used for model extraction
  through many queries; the paper only addresses membership inference.

## 11. How our project differs

| Aspect | NEXUS | Our project |
|---|---|---|
| Scope | Entire BERT-base / Llama-3-8B inference | One linear layer (DistilBERT classifier head, 768 to 2) |
| Library | SEAL + FHE-MP-CNN, C++ | OpenFHE, Python, Docker (x86 emulation) |
| FHE parameters | N' = 2^16, 1763-bit modulus, depth 35 | OpenFHE ring dimension 16384 (2^14, up to 8,192 slots), `HEStd_128_classic`, depth 2, scale 40/50/55 |
| Bootstrapping | Yes, over 60% of time | None |
| Model privacy | Yes: the client learns only the label | No: the server may use plaintext weights; protecting the model is out of scope |
| Matrix multiplication | Packed, compressed, offline-online | The matrix experiments encrypted each element separately. The classifier implemented two packed dot products using one encrypted feature vector and plaintext weights. |
| Non-linear functions | GELU, Softmax, LayerNorm, Argmax | None (stated limitation); Argmax done by the client after decryption |
| Output | Encrypted one-hot selection vector | Encrypted logits; client decrypts and takes Argmax |
| Threat model | Semi-honest client or server | Honest-but-curious server only |
| Security proof | Simulation-based, reduces to RLWE | None of our own; we cite the literature |
| Evaluation | Large-scale benchmarks on CPU/GPU, WAN simulation | Small local experiments: error, time per stage |

## 12. What we can reuse or learn from NEXUS

- **Packing.** We padded 768 features to 1,024 entries and encrypted the vector once. For each output, the server
  multiplied the packed features by the plaintext weights, summed the products with `EvalSum` and added the bias.
- **Accuracy-vs-parameters story:** it supports our RQ1/RQ2 framing and our scale-size experiment.
- **Evaluation style:** report accuracy on SST-2 for plaintext vs encrypted, as in Table V.
- **Honest scoping:** NEXUS names its adversary model precisely; we should do the same.

## References

All references are from the NEXUS paper's own list unless marked in Section 9. Cite the NDSS 2025 version in the report.
