"""Compare Khushboo's decrypted CKKS logits with the Module 3 plaintext logits (Module 5, Part B).

Inputs
  * classifier_head_data.npz  (Module 3)  -> Y_plain (872 x 2) and labels (872,)
  * decrypted_logits.csv      (Khushboo)  -> columns: sample_index, logit_0, logit_1

What it does
  1. loads and VALIDATES the decrypted CSV (columns, duplicates, NaN/inf, index range, row count, ordering)
  2. matches rows to Y_plain by sample_index (so subsets and shuffled rows still work)
  3. numerical error: mean absolute error (MAE) and maximum absolute error
  4. prediction agreement between plaintext and decrypted predictions
  5. classification accuracy of both, against the SST-2 labels
  6. saves a per-sample comparison CSV, a summary CSV and (optionally) four graphs

Usage (from the repository root):
    python dhruv-modules/src/plaintext/compare_secure_results.py
    python dhruv-modules/src/plaintext/compare_secure_results.py --plots
    python dhruv-modules/src/plaintext/compare_secure_results.py --decrypted path/to/decrypted_logits.csv --require-all

Only NumPy is required. Graphs need matplotlib (pip install matplotlib).
"""

import argparse
import csv
import math
import os
import sys

import numpy as np

NPZ_CANDIDATES = [
    "dhruv-modules/experiments/ai_results/classifier_head_data.npz",
    "experiments/ai_results/classifier_head_data.npz",
]
DECRYPTED_CANDIDATES = [
    "experiments/secure_inference/decrypted_logits.csv",
    "../experiments/secure_inference/decrypted_logits.csv",
    "decrypted_logits.csv",
]
REQUIRED_COLUMNS = ["sample_index", "logit_0", "logit_1"]


def first_existing(candidates):
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def fail(message):
    print(f"\nERROR: {message}", file=sys.stderr)
    sys.exit(1)


def load_reference(npz_path):
    data = np.load(npz_path)
    for key in ("Y_plain", "labels"):
        if key not in data.files:
            fail(f"{npz_path} has no array named '{key}' (found: {data.files}).")
    y_plain = np.asarray(data["Y_plain"], dtype=np.float64)
    labels = np.asarray(data["labels"]).astype(int)
    if y_plain.ndim != 2 or y_plain.shape[1] != 2:
        fail(f"Y_plain should have shape (N, 2), got {y_plain.shape}.")
    if len(labels) != len(y_plain):
        fail(f"labels ({len(labels)}) and Y_plain ({len(y_plain)}) have different lengths.")
    return y_plain, labels


def load_decrypted(csv_path, total_samples):
    """Read and validate the decrypted logits CSV. Returns (indices, logits) as NumPy arrays."""
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        header = reader.fieldnames or []
        missing = [c for c in REQUIRED_COLUMNS if c not in header]
        if missing:
            fail(f"{csv_path} is missing column(s) {missing}. Found columns: {header}. "
                 f"Expected: {REQUIRED_COLUMNS}.")
        rows = list(reader)

    if not rows:
        fail(f"{csv_path} has a header but no data rows.")

    indices, logits, bad_rows = [], [], []
    for line_no, row in enumerate(rows, start=2):  # line 1 is the header
        try:
            raw_index = float(row["sample_index"])
            if not raw_index.is_integer():
                raise ValueError("sample_index is not a whole number")
            value0 = float(row["logit_0"])
            value1 = float(row["logit_1"])
        except (TypeError, ValueError) as error:
            bad_rows.append(f"line {line_no}: {error}")
            continue
        indices.append(int(raw_index))
        logits.append((value0, value1))

    if bad_rows:
        fail("Could not read some rows:\n  " + "\n  ".join(bad_rows[:10]))

    indices = np.array(indices, dtype=int)
    logits = np.array(logits, dtype=np.float64)

    not_finite = ~np.isfinite(logits).all(axis=1)
    if not_finite.any():
        fail(f"NaN or infinite logits for sample_index values: {indices[not_finite][:10].tolist()}")

    out_of_range = (indices < 0) | (indices >= total_samples)
    if out_of_range.any():
        fail(f"sample_index outside 0..{total_samples - 1}: {indices[out_of_range][:10].tolist()}")

    unique, counts = np.unique(indices, return_counts=True)
    if (counts > 1).any():
        fail(f"Duplicate sample_index values: {unique[counts > 1][:10].tolist()}")

    if not np.all(np.diff(indices) > 0):
        print("WARNING: rows are not in ascending sample_index order. "
              "Matching by sample_index, so results are still correct.")

    return indices, logits


def metrics_summary(y_plain, y_dec, labels):
    errors = np.abs(y_plain - y_dec)
    plain_pred = y_plain.argmax(axis=1)
    dec_pred = y_dec.argmax(axis=1)
    agree = plain_pred == dec_pred
    plain_correct = plain_pred == labels
    dec_correct = dec_pred == labels

    margins = np.abs(y_plain[:, 1] - y_plain[:, 0])
    max_err = float(errors.max())
    summary = {
        "num_samples": len(labels),
        "mean_absolute_error": float(errors.mean()),
        "mean_absolute_error_logit_0": float(errors[:, 0].mean()),
        "mean_absolute_error_logit_1": float(errors[:, 1].mean()),
        "max_absolute_error": max_err,
        "rmse": float(np.sqrt((errors ** 2).mean())),
        "predictions_matching": int(agree.sum()),
        "prediction_agreement": float(agree.mean()),
        "predictions_changed": int((~agree).sum()),
        "plaintext_accuracy": float(plain_correct.mean()),
        "decrypted_accuracy": float(dec_correct.mean()),
        "accuracy_difference": float(dec_correct.mean() - plain_correct.mean()),
        "min_plaintext_logit_gap": float(margins.min()),
        "gap_to_max_error_ratio": (float(margins.min() / max_err) if max_err > 0 else float("inf")),
    }
    return summary, errors, plain_pred, dec_pred, agree, plain_correct, dec_correct


def fmt(value):
    """Short, readable numbers for the summary file."""
    return f"{value:.12g}" if isinstance(value, float) else str(value)


def full(value):
    """Full-precision number (exact round-trip) for per-sample values, so tiny errors are not rounded away."""
    return repr(float(value))


def save_comparison(path, idx, labels, y_plain, y_dec, errors, plain_pred, dec_pred, agree, plain_ok, dec_ok):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "sample_index", "label",
            "plain_logit_0", "plain_logit_1", "decrypted_logit_0", "decrypted_logit_1",
            "abs_error_logit_0", "abs_error_logit_1", "max_abs_error",
            "plain_prediction", "decrypted_prediction", "prediction_match",
            "plain_correct", "decrypted_correct",
        ])
        for k in range(len(idx)):
            writer.writerow([
                int(idx[k]), int(labels[k]),
                full(y_plain[k, 0]), full(y_plain[k, 1]),
                full(y_dec[k, 0]), full(y_dec[k, 1]),
                full(errors[k, 0]), full(errors[k, 1]), full(errors[k].max()),
                int(plain_pred[k]), int(dec_pred[k]), int(agree[k]),
                int(plain_ok[k]), int(dec_ok[k]),
            ])


def save_summary(path, summary):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["metric", "value"])
        for key, value in summary.items():
            writer.writerow([key, fmt(value)])


def make_plots(plot_dir, y_plain, y_dec, errors, summary):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("Skipping graphs: matplotlib is not installed (pip install matplotlib).")
        return []

    os.makedirs(plot_dir, exist_ok=True)
    saved = []

    # 1. plaintext vs decrypted logits
    fig, ax = plt.subplots(figsize=(5, 5))
    ax.scatter(y_plain[:, 0], y_dec[:, 0], s=8, label="logit_0 (negative)", alpha=0.6)
    ax.scatter(y_plain[:, 1], y_dec[:, 1], s=8, label="logit_1 (positive)", alpha=0.6)
    low = float(min(y_plain.min(), y_dec.min()))
    high = float(max(y_plain.max(), y_dec.max()))
    ax.plot([low, high], [low, high], "k--", linewidth=1, label="perfect match")
    ax.set_xlabel("Plaintext logit")
    ax.set_ylabel("Decrypted logit")
    ax.set_title("Plaintext vs decrypted logits")
    ax.legend()
    fig.tight_layout()
    path = os.path.join(plot_dir, "logits_plain_vs_decrypted.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    saved.append(path)

    # 2. error distribution (log10 scale; zero errors are floored)
    flat = np.maximum(errors.ravel(), 1e-18)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.hist(np.log10(flat), bins=30)
    ax.set_xlabel("log10(absolute error)")
    ax.set_ylabel("Number of logit values")
    ax.set_title("Numerical error distribution")
    fig.tight_layout()
    path = os.path.join(plot_dir, "error_distribution.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    saved.append(path)

    # 3. prediction agreement
    fig, ax = plt.subplots(figsize=(4, 4))
    matching = summary["predictions_matching"]
    changed = summary["predictions_changed"]
    ax.bar(["Same prediction", "Changed"], [matching, changed], color=["tab:green", "tab:red"])
    ax.set_ylabel("Number of samples")
    ax.set_title("Prediction agreement")
    fig.tight_layout()
    path = os.path.join(plot_dir, "prediction_agreement.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    saved.append(path)

    # 4. accuracy
    fig, ax = plt.subplots(figsize=(4, 4))
    values = [summary["plaintext_accuracy"], summary["decrypted_accuracy"]]
    ax.bar(["Plaintext", "Decrypted (CKKS)"], values, color=["tab:blue", "tab:orange"])
    ax.set_ylim(min(values) - 0.05 if min(values) > 0.05 else 0, 1.0)
    for pos, value in enumerate(values):
        ax.text(pos, value, f"{value:.4f}", ha="center", va="bottom")
    ax.set_ylabel("Accuracy on SST-2")
    ax.set_title("Classification accuracy")
    fig.tight_layout()
    path = os.path.join(plot_dir, "accuracy_comparison.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    saved.append(path)

    return saved


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--npz", default=None, help="Module 3 classifier_head_data.npz")
    parser.add_argument("--decrypted", default=None, help="Khushboo's decrypted_logits.csv")
    parser.add_argument("--out-dir", default=None,
                        help="where to write results (default: folder containing the .npz)")
    parser.add_argument("--require-all", action="store_true",
                        help="fail unless every sample from the .npz is present")
    parser.add_argument("--plots", action="store_true", help="also save graphs (needs matplotlib)")
    args = parser.parse_args()

    npz_path = args.npz or first_existing(NPZ_CANDIDATES)
    if not npz_path or not os.path.exists(npz_path):
        fail("Could not find classifier_head_data.npz. Pass it with --npz PATH.")
    decrypted_path = args.decrypted or first_existing(DECRYPTED_CANDIDATES)
    if not decrypted_path or not os.path.exists(decrypted_path):
        fail("Could not find decrypted_logits.csv. Pass it with --decrypted PATH.")
    out_dir = args.out_dir or os.path.dirname(os.path.abspath(npz_path))
    os.makedirs(out_dir, exist_ok=True)

    print(f"Reference data : {npz_path}")
    print(f"Decrypted logits: {decrypted_path}")

    y_plain_all, labels_all = load_reference(npz_path)
    total = len(y_plain_all)
    indices, y_dec = load_decrypted(decrypted_path, total)

    if len(indices) != total:
        message = f"decrypted CSV has {len(indices)} of {total} samples"
        if args.require_all:
            fail(message + " (--require-all was set).")
        print(f"NOTE: {message}. Evaluating this subset only.")

    # Match by sample_index: pick the reference rows for exactly the samples we received.
    y_plain = y_plain_all[indices]
    labels = labels_all[indices]

    summary, errors, plain_pred, dec_pred, agree, plain_ok, dec_ok = metrics_summary(y_plain, y_dec, labels)

    comparison_path = os.path.join(out_dir, "module5_comparison.csv")
    summary_path = os.path.join(out_dir, "module5_comparison_summary.csv")
    save_comparison(comparison_path, indices, labels, y_plain, y_dec, errors,
                    plain_pred, dec_pred, agree, plain_ok, dec_ok)
    save_summary(summary_path, summary)

    print("\n=== Module 5 comparison ===")
    for key, value in summary.items():
        print(f"{key}: {fmt(value)}")

    changed = indices[~agree]
    if len(changed):
        print(f"\nSamples whose prediction CHANGED: {changed[:20].tolist()}"
              + (" ..." if len(changed) > 20 else ""))

    print(f"\nSaved: {comparison_path}")
    print(f"Saved: {summary_path}")

    if args.plots:
        for path in make_plots(os.path.join(out_dir, "module5_plots"), y_plain, y_dec, errors, summary):
            print(f"Saved: {path}")


if __name__ == "__main__":
    main()
