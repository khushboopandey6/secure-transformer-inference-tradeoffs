"""Extract the linear operation Y = XW + b that we will encrypt (Module 3).

Chosen operation: the FINAL classification layer of DistilBERT
(model.classifier, Linear 768 -> 2).

  X : 768-dim hidden vector that DistilBERT feeds into the classifier
      (one row per sentence)
  W : 768 x 2 weight matrix
  b : 2 bias values
  Y : 2 logits (negative, positive); prediction = argmax(Y)

Why this layer:
  * It is exactly the "Y = XW + b" form named in the project plan.
  * It is small enough for CKKS (768-slot vector, 2 outputs).
  * The output decides the prediction, so we can measure whether CKKS error
    changes the predicted label (RQ1: downstream prediction quality).

Everything is saved to experiments/ai_results/classifier_head_data.npz so the
HE side (Docker/OpenFHE) only needs NumPy to load it - no torch required there.

Usage (repository root):
    python src/plaintext/linear_layer.py
    python src/plaintext/linear_layer.py --limit 50
"""

import argparse
import csv
import os
import time

import numpy as np


def plaintext_linear(X, W, b):
    """Plaintext reference: Y = XW + b  (X: n x d, W: d x k, b: k)."""
    return X @ W + b


def extract(limit, batch_size, out_dir):
    # Imported here so plaintext_linear() can be reused/tested without torch.
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    from distilbert_baseline import MODEL_NAME
    from load_dataset import load_sst2

    data = load_sst2(limit=limit)
    sentences = list(data["sentence"])
    labels = np.array(data["label"])

    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME)
    model.eval()

    # Capture the INPUT of model.classifier with a forward hook.
    captured = []
    handle = model.classifier.register_forward_hook(
        lambda module, inputs, output: captured.append(inputs[0].detach().cpu())
    )

    model_logits = []
    for start in range(0, len(sentences), batch_size):
        encoded = tokenizer(
            sentences[start:start + batch_size],
            padding=True, truncation=True, max_length=128,
            return_tensors="pt",
        )
        with torch.no_grad():
            model_logits.append(model(**encoded).logits.cpu())
    handle.remove()

    X = torch.cat(captured).numpy().astype(np.float64)           # n x 768
    model_logits = torch.cat(model_logits).numpy().astype(np.float64)
    # torch stores Linear weight as (out, in); we want W as (in, out).
    W = model.classifier.weight.detach().cpu().numpy().T.astype(np.float64)
    b = model.classifier.bias.detach().cpu().numpy().astype(np.float64)

    Y = plaintext_linear(X, W, b)

    # Sanity check: our NumPy XW + b must reproduce the model's own logits
    # (tiny differences are only float32 vs float64).
    max_diff = float(np.max(np.abs(Y - model_logits)))
    predictions = Y.argmax(axis=1)
    accuracy = float((predictions == labels).mean())

    # Plaintext cost of this one operation, per single example.
    x0 = X[:1]
    repeats = 10000
    t0 = time.perf_counter()
    for _ in range(repeats):
        plaintext_linear(x0, W, b)
    per_example_ms = (time.perf_counter() - t0) / repeats * 1000

    os.makedirs(out_dir, exist_ok=True)
    np.savez(
        os.path.join(out_dir, "classifier_head_data.npz"),
        X=X, W=W, b=b, Y_plain=Y, labels=labels,
    )

    summary_file = os.path.join(out_dir, "linear_layer_summary.csv")
    with open(summary_file, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "num_examples", "input_dim", "output_dim",
            "max_abs_diff_vs_model_logits", "accuracy_from_Y",
            "plaintext_linear_ms_per_example",
        ])
        writer.writerow([
            len(sentences), X.shape[1], W.shape[1],
            f"{max_diff:.3e}", f"{accuracy:.6f}", f"{per_example_ms:.6f}",
        ])

    print(f"X shape: {X.shape}   W shape: {W.shape}   b shape: {b.shape}")
    print(f"Max |XW+b - model logits|: {max_diff:.3e}")
    print(f"Accuracy using Y = XW + b: {accuracy:.4f}")
    print(f"Plaintext XW+b time per example: {per_example_ms:.6f} ms")
    print(f"Saved data    -> {out_dir}/classifier_head_data.npz")
    print(f"Saved summary -> {summary_file}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--out-dir", default="experiments/ai_results")
    args = parser.parse_args()
    extract(args.limit, args.batch_size, args.out_dir)
