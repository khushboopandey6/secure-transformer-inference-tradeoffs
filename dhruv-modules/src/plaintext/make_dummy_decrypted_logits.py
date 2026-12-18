"""Create a DUMMY decrypted_logits.csv to test compare_secure_results.py before the real CKKS output exists.

The dummy file is Y_plain plus random noise, written in the agreed format:
    sample_index,logit_0,logit_1

It is written to a file named dummy_decrypted_logits.csv next to the .npz by default, so it can never
overwrite Khushboo's real experiments/secure_inference/decrypted_logits.csv. Do not commit dummy files.

Examples (from the repository root):
    python dhruv-modules/src/plaintext/make_dummy_decrypted_logits.py                    # tiny noise, all 872 samples
    python dhruv-modules/src/plaintext/make_dummy_decrypted_logits.py --noise 0          # perfect copy
    python dhruv-modules/src/plaintext/make_dummy_decrypted_logits.py --noise 3          # big noise: some predictions flip
    python dhruv-modules/src/plaintext/make_dummy_decrypted_logits.py --n 100            # first 100 samples only
    python dhruv-modules/src/plaintext/make_dummy_decrypted_logits.py --n 100 --random-subset --shuffle
"""

import argparse
import csv
import os

import numpy as np

DEFAULT_NPZ = [
    "dhruv-modules/experiments/ai_results/classifier_head_data.npz",
    "experiments/ai_results/classifier_head_data.npz",
]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--npz", default=None)
    parser.add_argument("--out", default=None, help="output CSV (default: dummy_decrypted_logits.csv next to the .npz)")
    parser.add_argument("--noise", type=float, default=1e-8, help="standard deviation of Gaussian noise (default 1e-8)")
    parser.add_argument("--n", type=int, default=None, help="number of samples to include (default: all)")
    parser.add_argument("--random-subset", action="store_true", help="pick the subset at random instead of the first n")
    parser.add_argument("--shuffle", action="store_true", help="write rows in random order (tests sample_index matching)")
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    npz_path = args.npz or next((p for p in DEFAULT_NPZ if os.path.exists(p)), None)
    if not npz_path:
        raise SystemExit("Could not find classifier_head_data.npz. Pass it with --npz PATH.")
    out_path = args.out or os.path.join(os.path.dirname(os.path.abspath(npz_path)), "dummy_decrypted_logits.csv")

    rng = np.random.default_rng(args.seed)
    y_plain = np.load(npz_path)["Y_plain"].astype(np.float64)
    total = len(y_plain)

    count = total if args.n is None else min(args.n, total)
    if args.random_subset:
        indices = np.sort(rng.choice(total, size=count, replace=False))
    else:
        indices = np.arange(count)
    if args.shuffle:
        rng.shuffle(indices)

    noisy = y_plain[indices] + rng.normal(0.0, args.noise, size=(len(indices), 2)) if args.noise > 0 else y_plain[indices]

    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["sample_index", "logit_0", "logit_1"])
        for index, (a, b) in zip(indices, noisy):
            writer.writerow([int(index), repr(float(a)), repr(float(b))])  # full precision

    print(f"Wrote {len(indices)} dummy rows (noise std {args.noise}) to {out_path}")
    print("This is TEST DATA. Do not commit it and do not report it as a result.")


if __name__ == "__main__":
    main()
