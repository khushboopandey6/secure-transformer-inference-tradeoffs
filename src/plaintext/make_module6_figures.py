"""Build the Module 6 graphs and summary table from the project's result files.

Reads (all already in the repository):
  experiments/secure_inference/secure_inference_performance.csv          (per-sample timing and sizes)
  experiments/secure_inference/secure_inference_performance_summary.csv  (one-time timings, configuration)
  experiments/module_6_evaluation/memory_usage.csv                      (raw process readings)
  experiments/module_6_evaluation/parameter_comparison.csv
  experiments/module_6_evaluation/plaintext_performance.csv
  experiments/ai_results/plaintext_baseline_summary.csv
  experiments/ai_results/linear_layer_summary.csv
  experiments/ai_results/plaintext_predictions.csv
  experiments/ai_results/module5_comparison_summary.csv

Writes to experiments/module_6_evaluation/:
  figures/*.png
  memory_usage_summary.csv       (count, mean, minimum and maximum per stage)
  module6_summary_table.csv      (metric, value, source file)

Usage (from the repository root):
    python src/plaintext/make_module6_figures.py

Needs NumPy and matplotlib only.
"""

import csv
import math
import os
import statistics
import sys

import numpy as np

SECURE = "experiments/secure_inference"
MODULE6 = "experiments/module_6_evaluation"
AI = "experiments/ai_results"

MEMORY_STAGES = (
    "initial_memory", "after_context_creation", "after_key_generation",
    "after_encryption", "after_server_computation", "after_decryption",
)

FILES = {
    "per_sample": f"{SECURE}/secure_inference_performance.csv",
    "perf_summary": f"{SECURE}/secure_inference_performance_summary.csv",
    "memory_raw": f"{MODULE6}/memory_usage.csv",
    "memory": f"{MODULE6}/memory_usage_summary.csv",
    "parameters": f"{MODULE6}/parameter_comparison.csv",
    "plain_layer_khushboo": f"{MODULE6}/plaintext_performance.csv",
    "plain_model": f"{AI}/plaintext_baseline_summary.csv",
    "plain_layer_dhruv": f"{AI}/linear_layer_summary.csv",
    "predictions": f"{AI}/plaintext_predictions.csv",
    "accuracy": f"{AI}/module5_comparison_summary.csv",
}


def fail(message):
    print(f"\nERROR: {message}", file=sys.stderr)
    sys.exit(1)


def read_rows(key):
    path = FILES[key]
    if not os.path.exists(path):
        fail(f"Missing file: {path}\nRun from the repository root and check the input paths listed at the top of this script.")
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def rebuild_memory_summary():
    """Use one set of fresh stage statistics for the CSV, table and plot."""
    readings = {stage: [] for stage in MEMORY_STAGES}
    for line, row in enumerate(read_rows("memory_raw"), start=2):
        stage = row.get("stage")
        if stage not in readings:
            fail(f"Unknown stage {stage!r} in memory_usage.csv on line {line}.")
        try:
            value = float(row["memory_usage_mb"])
        except (KeyError, TypeError, ValueError):
            fail(f"Invalid memory_usage_mb in memory_usage.csv on line {line}.")
        if not math.isfinite(value) or value < 0:
            fail(f"Invalid memory reading in memory_usage.csv on line {line}: {value}")
        readings[stage].append(value)

    # Validate every stage before replacing an existing summary.
    summary = {}
    for stage, values in readings.items():
        if not values:
            fail(f"No readings for {stage} in memory_usage.csv.")
        summary[stage] = {
            "stage": stage,
            "measurement_count": len(values),
            "average_memory_mb": round(statistics.fmean(values), 2),
            "minimum_memory_mb": round(min(values), 2),
            "maximum_memory_mb": round(max(values), 2),
        }

    with open(FILES["memory"], "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary[MEMORY_STAGES[0]]))
        writer.writeheader()
        writer.writerows(summary.values())
    return summary


def average_ranks(values):
    """Ranks 1..n, ties get the average rank (needed for Spearman correlation)."""
    values = np.asarray(values, dtype=float)
    order = np.argsort(values, kind="mergesort")
    ranks = np.empty(len(values))
    i = 0
    while i < len(values):
        j = i
        while j + 1 < len(values) and values[order[j + 1]] == values[order[i]]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    return ranks


def spearman(a, b):
    ra, rb = average_ranks(a), average_ranks(b)
    return float(np.corrcoef(ra, rb)[0, 1])


def main():
    out_dir = MODULE6
    fig_dir = os.path.join(out_dir, "figures")
    os.makedirs(fig_dir, exist_ok=True)

    # ---------- load ----------
    per_sample = read_rows("per_sample")
    enc = np.array([float(r["encryption_time_seconds"]) for r in per_sample])
    srv = np.array([float(r["server_computation_time_seconds"]) for r in per_sample])
    dec = np.array([float(r["decryption_time_seconds"]) for r in per_sample])
    tot = np.array([float(r["inference_time_seconds"]) for r in per_sample])
    in_sizes = {int(r["input_ciphertext_size_bytes"]) for r in per_sample}
    out_sizes = {int(r["output_ciphertext_size_bytes"]) for r in per_sample}
    sample_idx = np.array([int(r["sample_index"]) for r in per_sample])

    summary = {r["metric"]: float(r["value"]) for r in read_rows("perf_summary")}
    memory = rebuild_memory_summary()
    params = read_rows("parameters")
    plain_layer_k = float(read_rows("plain_layer_khushboo")[0]["average_time_per_sample_seconds"])
    plain_model = read_rows("plain_model")[0]
    plain_model_ms = float(plain_model["single_latency_mean_ms"])
    plain_layer_d_ms = float(read_rows("plain_layer_dhruv")[0]["plaintext_linear_ms_per_example"])
    acc = {r["metric"]: float(r["value"]) for r in read_rows("accuracy")}

    # sentence length and label for the timing-vs-content check
    predictions = read_rows("predictions")
    by_idx = {int(r["idx"]): r for r in predictions}
    words = np.array([len(by_idx[int(i)]["sentence"].split()) for i in sample_idx], dtype=float)
    labels = np.array([int(by_idx[int(i)]["label"]) for i in sample_idx], dtype=float)

    # ---------- summary table ----------
    table = []

    def add(metric, value, source):
        table.append((metric, value, source))

    add("num_samples", len(per_sample), FILES["per_sample"])
    add("plaintext_accuracy", acc["plaintext_accuracy"], FILES["accuracy"])
    add("decrypted_accuracy", acc["decrypted_accuracy"], FILES["accuracy"])
    add("predictions_changed", int(acc["predictions_changed"]), FILES["accuracy"])
    add("mean_absolute_error", acc["mean_absolute_error"], FILES["accuracy"])
    add("max_absolute_error", acc["max_absolute_error"], FILES["accuracy"])
    add("min_plaintext_logit_gap", acc["min_plaintext_logit_gap"], FILES["accuracy"])

    for name, values in (("encryption", enc), ("server_computation", srv), ("decryption", dec), ("total_per_sample", tot)):
        add(f"encrypted_{name}_mean_s", float(values.mean()), FILES["per_sample"])
        add(f"encrypted_{name}_median_s", float(np.median(values)), FILES["per_sample"])
        add(f"encrypted_{name}_stdev_s", float(values.std(ddof=1)), FILES["per_sample"])
    add("server_share_of_sample_time", float(srv.mean() / tot.mean()), FILES["per_sample"])
    add("context_creation_s", summary["context_creation_time"], FILES["perf_summary"])
    add("key_generation_s", summary["key_generation_time"], FILES["perf_summary"])
    add("input_ciphertext_bytes", int(summary["average_input_ciphertext_size"]), FILES["perf_summary"])
    add("output_ciphertext_bytes_both_logits", int(summary["average_output_ciphertext_size"]), FILES["perf_summary"])
    add("ring_dimension", int(summary["ring_dimension"]), FILES["perf_summary"])

    add("plaintext_whole_model_single_latency_ms", plain_model_ms, FILES["plain_model"])
    add("plaintext_layer_ms_per_sample_loop", plain_layer_k * 1000, FILES["plain_layer_khushboo"])
    add("plaintext_layer_ms_repeated_single_call", plain_layer_d_ms, FILES["plain_layer_dhruv"])
    add("overhead_vs_plaintext_whole_model", float(tot.mean() * 1000 / plain_model_ms), "computed")
    add("overhead_vs_plaintext_layer_loop", float(tot.mean() / plain_layer_k), "computed")
    add("overhead_vs_plaintext_layer_single_call", float(tot.mean() * 1000 / plain_layer_d_ms), "computed")

    for stage in MEMORY_STAGES:
        add(f"memory_{stage}_avg_mb", memory[stage]["average_memory_mb"], FILES["memory"])
    peak_memory = max(m["maximum_memory_mb"] for m in memory.values())
    add("memory_peak_mb", peak_memory, FILES["memory"])
    add("memory_increase_over_start_mb", peak_memory - memory["initial_memory"]["average_memory_mb"], FILES["memory"])

    add("distinct_input_ciphertext_sizes", len(in_sizes), FILES["per_sample"])
    add("distinct_output_ciphertext_sizes", len(out_sizes), FILES["per_sample"])
    n = len(per_sample)
    add("spearman_server_time_vs_word_count", spearman(srv, words), "computed")
    add("spearman_server_time_vs_label", spearman(srv, labels), "computed")
    add("spearman_server_time_vs_sample_index", spearman(srv, sample_idx), "computed")
    add("spearman_5pct_threshold_abs", float(1.96 / np.sqrt(n - 1)), "computed (approximate)")

    with open(os.path.join(out_dir, "module6_summary_table.csv"), "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["metric", "value", "source"])
        for metric, value, source in table:
            writer.writerow([metric, repr(value) if isinstance(value, float) else value, source])

    # ---------- figures ----------
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib is not installed (pip install matplotlib); the table was saved, graphs were skipped.")
        return

    saved = []

    # 1. time per stage
    fig, ax = plt.subplots(figsize=(6, 4))
    stages = ["Encryption", "Server\ncomputation", "Decryption"]
    means = [enc.mean(), srv.mean(), dec.mean()]
    spreads = [enc.std(ddof=1), srv.std(ddof=1), dec.std(ddof=1)]
    bars = ax.bar(stages, means, yerr=spreads, capsize=4, color=["tab:blue", "tab:orange", "tab:green"])
    for bar, value, spread in zip(bars, means, spreads):
        # place the label above the error bar so they do not overlap
        ax.text(bar.get_x() + bar.get_width() / 2, value + spread + 0.015, f"{value:.3f} s", ha="center", va="bottom")
    ax.set_ylim(0, max(m + s for m, s in zip(means, spreads)) * 1.15)
    ax.set_ylabel("Mean time per sample (seconds)")
    ax.set_title("Encrypted inference: time per stage (872 samples)")
    fig.tight_layout()
    path = os.path.join(fig_dir, "performance_breakdown.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    saved.append(path)

    # 2. overhead versus plaintext (log scale)
    fig, ax = plt.subplots(figsize=(7, 3.8))
    labels_bar = ["Plaintext classifier layer\n(per-sample loop)", "Plaintext whole DistilBERT\n(one sentence)", "Encrypted classifier layer\n(one sample)"]
    values_ms = [plain_layer_k * 1000, plain_model_ms, tot.mean() * 1000]
    bars = ax.barh(labels_bar, values_ms, color=["tab:blue", "tab:blue", "tab:red"])
    ax.set_xscale("log")
    for bar, value in zip(bars, values_ms):
        ax.text(value * 1.15, bar.get_y() + bar.get_height() / 2, f"{value:,.3f} ms", va="center")
    ax.set_xlabel("Time per sample (milliseconds, log scale)")
    ax.set_title("Cost of encryption compared with plaintext")
    ax.set_xlim(right=max(values_ms) * 80)
    fig.tight_layout()
    path = os.path.join(fig_dir, "overhead_comparison.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    saved.append(path)

    # 3. memory by stage
    pretty = ["Start", "After\ncontext", "After key\ngeneration", "After\nencryption", "After server\ncomputation", "After\ndecryption"]
    mem_values = [memory[s]["average_memory_mb"] for s in MEMORY_STAGES]
    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.bar(pretty, mem_values, color="tab:purple")
    for bar, value in zip(bars, mem_values):
        ax.text(bar.get_x() + bar.get_width() / 2, value, f"{value:.0f}", ha="center", va="bottom")
    ax.set_ylabel("Process memory (MB, average)")
    ax.set_title("Memory use during encrypted inference")
    fig.tight_layout()
    path = os.path.join(fig_dir, "memory_by_stage.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    saved.append(path)

    # 4. error versus scaling modulus size (Module 4 configurations)
    prec = [r for r in params if r["experiment"] == "CKKS Precision"]
    sizes = [int(r["parameter_value"]) for r in prec]
    avg_err = [float(r["average_numerical_error"]) for r in prec]
    mean_max_err = [float(r["mean_of_per_run_maxima"]) for r in prec]
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(sizes, avg_err, "o-", label="Average error")
    ax.plot(sizes, mean_max_err, "s--", label="Mean of per-run maxima")
    ax.set_yscale("log")
    ax.set_xticks(sizes)
    ax.set_xlabel("Scaling modulus size (bits)")
    ax.set_ylabel("Absolute error (log scale)")
    ax.set_title("CKKS numerical error vs scaling modulus size")
    ax.legend()
    fig.tight_layout()
    path = os.path.join(fig_dir, "error_vs_scaling_size.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    saved.append(path)

    # 5. distribution of per-sample time
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.hist(tot, bins=30, color="tab:gray")
    ax.axvline(tot.mean(), color="tab:red", linestyle="--", label=f"mean {tot.mean():.2f} s")
    ax.set_xlabel("Time for one encrypted sample (seconds)")
    ax.set_ylabel("Number of samples")
    ax.set_title("Variation in encrypted inference time")
    ax.legend()
    fig.tight_layout()
    path = os.path.join(fig_dir, "timing_distribution.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    saved.append(path)

    print("Saved:", FILES["memory"])
    print("Saved:", os.path.join(out_dir, "module6_summary_table.csv"))
    for path in saved:
        print("Saved:", path)
    print()
    for metric, value, source in table:
        print(f"{metric}: {value}")


if __name__ == "__main__":
    main()
