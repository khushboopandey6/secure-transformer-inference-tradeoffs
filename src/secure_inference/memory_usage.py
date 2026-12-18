import os
import csv
import time
import psutil
import numpy as np

from src.secure_inference.protocol import (
    create_crypto_context,
    generate_keys,
    prepare_input,
    encrypt_input,
    decrypt_logits,
)

from src.secure_inference.server import process_request


DATA_PATH = "dhruv-modules/experiments/ai_results/classifier_head_data.npz"
OUTPUT_PATH = "experiments/module_6_evaluation/memory_usage.csv"


def get_memory_mb(process):
    return process.memory_info().rss / (1024 * 1024)


def record_memory(rows, process, stage, sample_index=None):
    memory_mb = get_memory_mb(process)

    rows.append({
        "stage": stage,
        "sample_index": sample_index,
        "memory_usage_mb": memory_mb
    })

    print(f"{stage}: {memory_mb:.2f} MB")


def main():
    process = psutil.Process(os.getpid())
    memory_rows = []

    print("Loading classifier data...")

    data = np.load(DATA_PATH)
    X = data["X"]
    W = data["W"]
    b = data["b"]

    record_memory(memory_rows, process, "initial_memory")

    print("\n1. Creating CKKS context...")

    cc = create_crypto_context()
    record_memory(memory_rows, process, "after_context_creation")

    print("\n2. Generating keys...")

    keys = generate_keys(cc)
    record_memory(memory_rows, process, "after_key_generation")

    print("\n3. Running encrypted inference on 872 samples...")

    sample_count = len(X)

    for i in range(sample_count):
        padded_x = prepare_input(X[i])

        encrypted_x = encrypt_input(
            cc,
            keys.publicKey,
            padded_x
        )

        record_memory(
            memory_rows,
            process,
            "after_encryption",
            i
        )

        encrypted_logits = process_request(
            cc,
            encrypted_x,
            W,
            b
        )

        record_memory(
            memory_rows,
            process,
            "after_server_computation",
            i
        )

        decrypt_logits(
            cc,
            keys.secretKey,
            encrypted_logits
        )

        record_memory(
            memory_rows,
            process,
            "after_decryption",
            i
        )

        if (i + 1) % 100 == 0:
            print(f"Processed {i + 1}/{sample_count} samples")

    os.makedirs(
        os.path.dirname(OUTPUT_PATH),
        exist_ok=True
    )

    with open(OUTPUT_PATH, "w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "stage",
                "sample_index",
                "memory_usage_mb"
            ]
        )

        writer.writeheader()
        writer.writerows(memory_rows)

    print("\nMemory measurement completed!")
    print("Total samples:", sample_count)
    print("Results saved to:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
