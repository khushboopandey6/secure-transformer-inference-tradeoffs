"""Plaintext DistilBERT baseline on SST-2 (Module 3).

Records:
  * per-example predictions, logits and correctness
  * overall accuracy
  * batched inference time (throughput)
  * single-example latency (batch size 1) - this is the fair comparison for
    encrypted inference, because the HE prototype handles one input at a time.

Usage (from the repository root):
    python src/plaintext/distilbert_baseline.py
    python src/plaintext/distilbert_baseline.py --limit 100      # quick test
"""

import argparse
import csv
import os
import platform
import statistics
import time

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from load_dataset import load_sst2

MODEL_NAME = "distilbert/distilbert-base-uncased-finetuned-sst-2-english"
LABELS = {0: "NEGATIVE", 1: "POSITIVE"}


def load_model():
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME)
    model.eval()
    return tokenizer, model


def run_batches(tokenizer, model, sentences, batch_size):
    """Predict in batches. Returns (logits, tokenization_s, model_s)."""
    all_logits = []
    tokenization_time = 0.0
    model_time = 0.0

    for start in range(0, len(sentences), batch_size):
        batch = sentences[start:start + batch_size]

        t0 = time.perf_counter()
        encoded = tokenizer(
            batch,
            padding=True,
            truncation=True,
            max_length=128,
            return_tensors="pt",
        )
        tokenization_time += time.perf_counter() - t0

        t0 = time.perf_counter()
        with torch.no_grad():
            logits = model(**encoded).logits
        model_time += time.perf_counter() - t0

        all_logits.append(logits)

    return torch.cat(all_logits), tokenization_time, model_time


def single_example_latency(tokenizer, model, sentences):
    """Latency (ms) for one sentence at a time, tokenization included."""
    times = []

    for sentence in sentences:
        t0 = time.perf_counter()
        encoded = tokenizer(
            sentence,
            truncation=True,
            max_length=128,
            return_tensors="pt",
        )
        with torch.no_grad():
            model(**encoded)
        times.append((time.perf_counter() - t0) * 1000)

    return times


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=None,
                        help="use only the first N sentences")
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--latency-samples", type=int, default=100,
                        help="how many sentences to time one-by-one")
    parser.add_argument("--out-dir", default="experiments/ai_results")
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)

    print("Loading SST-2 validation split...")
    data = load_sst2(limit=args.limit)
    sentences = list(data["sentence"])
    labels = list(data["label"])

    print(f"Loading {MODEL_NAME} ...")
    tokenizer, model = load_model()

    # Warm-up so the first (slow) call does not distort the timings.
    run_batches(tokenizer, model, sentences[:4], batch_size=4)

    print(f"Running inference on {len(sentences)} sentences...")
    logits, tok_time, model_time = run_batches(
        tokenizer, model, sentences, args.batch_size
    )

    probabilities = torch.softmax(logits, dim=-1)
    predictions = logits.argmax(dim=-1).tolist()
    correct = [int(p == y) for p, y in zip(predictions, labels)]
    accuracy = sum(correct) / len(correct)

    print("Timing single-example latency...")
    n_lat = min(args.latency_samples, len(sentences))
    latencies = single_example_latency(tokenizer, model, sentences[:n_lat])

    # Per-example predictions
    pred_file = os.path.join(args.out_dir, "plaintext_predictions.csv")
    with open(pred_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "idx", "sentence", "label", "prediction", "correct",
            "logit_negative", "logit_positive", "prob_positive",
        ])
        for i in range(len(sentences)):
            writer.writerow([
                i, sentences[i], labels[i], predictions[i], correct[i],
                f"{logits[i, 0].item():.6f}",
                f"{logits[i, 1].item():.6f}",
                f"{probabilities[i, 1].item():.6f}",
            ])

    # Summary
    summary_file = os.path.join(args.out_dir, "plaintext_baseline_summary.csv")
    summary = {
        "model": MODEL_NAME,
        "dataset": "GLUE SST-2 validation",
        "num_examples": len(sentences),
        "accuracy": round(accuracy, 6),
        "batch_size": args.batch_size,
        "total_tokenization_s": round(tok_time, 4),
        "total_model_s": round(model_time, 4),
        "avg_model_ms_per_example_batched": round(
            model_time / len(sentences) * 1000, 4),
        "single_latency_samples": n_lat,
        "single_latency_mean_ms": round(statistics.mean(latencies), 4),
        "single_latency_median_ms": round(statistics.median(latencies), 4),
        "single_latency_stdev_ms": round(
            statistics.stdev(latencies), 4) if n_lat > 1 else 0.0,
        "device": "cpu",
        "torch_version": torch.__version__,
        "cpu_threads": torch.get_num_threads(),
        "machine": platform.machine(),
    }
    with open(summary_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary.keys()))
        writer.writeheader()
        writer.writerow(summary)

    print("\n=== Plaintext baseline ===")
    for key, value in summary.items():
        print(f"{key}: {value}")
    print(f"\nSaved: {pred_file}")
    print(f"Saved: {summary_file}")


if __name__ == "__main__":
    main()
