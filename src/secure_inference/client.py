import time
import os
import csv
import numpy as np

from src.secure_inference.protocol import (
    create_crypto_context,
    generate_keys,
    prepare_input,
    encrypt_input,
    decrypt_logits,
    get_ciphertext_size
)

from src.secure_inference.server import process_request


# Load the classifier data
data = np.load(
    "dhruv-modules/experiments/ai_results/classifier_head_data.npz",
    allow_pickle=False
)

X = data["X"]
W = data["W"]
b = data["b"]
Y_plain = data["Y_plain"]


# Set up encryption
start_time = time.perf_counter()
cc = create_crypto_context()
context_time = time.perf_counter() - start_time

print("CKKS ring dimension:", cc.GetRingDimension())

start_time = time.perf_counter()
keys = generate_keys(cc)
key_generation_time = time.perf_counter() - start_time


# Store all decrypted results and timing results
all_results = []
performance_rows = []
input_ciphertext_sizes = []
output_ciphertext_sizes = []

encryption_times = []
server_times = []
decryption_times = []

total_start = time.perf_counter()


# Process every input
for i in range(len(X)):

    x = X[i]

    # Encrypt the input
    padded_x = prepare_input(x)

    start_time = time.perf_counter()
    encrypted_x = encrypt_input(
        cc,
        keys.publicKey,
        padded_x
    )
    encryption_time = time.perf_counter() - start_time
    input_size = get_ciphertext_size(encrypted_x)

    # Send encrypted input to the server
    start_time = time.perf_counter()
    encrypted_logits = process_request(
        cc,
        encrypted_x,
        W,
        b
    )
    server_time = time.perf_counter() - start_time
    output_size = sum(get_ciphertext_size(item) for item in encrypted_logits)

    # Decrypt the server's response
    start_time = time.perf_counter()
    results = decrypt_logits(
        cc,
        keys.secretKey,
        encrypted_logits
    )
    decryption_time = time.perf_counter() - start_time

    all_results.append(results)

    encryption_times.append(encryption_time)
    server_times.append(server_time)
    decryption_times.append(decryption_time)
    input_ciphertext_sizes.append(input_size)
    output_ciphertext_sizes.append(output_size)

    performance_rows.append([
        i,
        encryption_time,
        server_time,
        decryption_time,
        encryption_time + server_time + decryption_time,
        input_size,
        output_size
    ])

    if (i + 1) % 100 == 0:
        print("Processed", i + 1, "samples")


total_time = time.perf_counter() - total_start

# Convert results into a NumPy array
all_results = np.array(all_results)

# Add sample numbers
sample_indices = np.arange(len(X))

output_data = np.column_stack((
    sample_indices,
    all_results
))


# Create output folder if needed
os.makedirs("experiments/secure_inference", exist_ok=True)


# Save results with full precision
np.savetxt(
    "experiments/secure_inference/decrypted_logits.csv",
    output_data,
    delimiter=",",
    header="sample_index,logit_0,logit_1",
    comments="",
    fmt=["%d", "%.17g", "%.17g"]
)


# Save per-sample performance
with open(
    "experiments/secure_inference/secure_inference_performance.csv",
    "w",
    newline=""
) as file:

    writer = csv.writer(file)

    writer.writerow([
        "sample_index",
        "encryption_time_seconds",
        "server_computation_time_seconds",
        "decryption_time_seconds",
        "inference_time_seconds",
        "input_ciphertext_size_bytes",
        "output_ciphertext_size_bytes"
    ])

    writer.writerows(performance_rows)


# Save performance summary
with open(
    "experiments/secure_inference/secure_inference_performance_summary.csv",
    "w",
    newline=""
) as file:

    writer = csv.writer(file)

    writer.writerow(["metric", "value", "unit"])

    writer.writerow(["context_creation_time", context_time, "seconds"])
    writer.writerow(["key_generation_time", key_generation_time, "seconds"])
    writer.writerow(["total_inference_time", total_time, "seconds"])
    writer.writerow(["average_encryption_time", np.mean(encryption_times), "seconds"])
    writer.writerow(["average_server_computation_time", np.mean(server_times), "seconds"])
    writer.writerow(["average_decryption_time", np.mean(decryption_times), "seconds"])
    writer.writerow(["total_samples", len(X), "samples"])
    writer.writerow(["ring_dimension", cc.GetRingDimension(), "dimension"])
    writer.writerow(["average_input_ciphertext_size", np.mean(input_ciphertext_sizes), "bytes"])
    writer.writerow(["average_output_ciphertext_size", np.mean(output_ciphertext_sizes), "bytes"])


# Compare encrypted and plaintext results
errors = np.abs(all_results - Y_plain)

print("\nAll samples processed!")
print("Total samples:", len(all_results))
print("Results shape:", all_results.shape)
print("Mean absolute error:", np.mean(errors))
print("Maximum absolute error:", np.max(errors))
print("Context creation time:", context_time, "seconds")
print("Key generation time:", key_generation_time, "seconds")
print("Total inference time:", total_time, "seconds")
print("Average encryption time:", np.mean(encryption_times), "seconds")
print("Average server computation time:", np.mean(server_times), "seconds")
print("Average decryption time:", np.mean(decryption_times), "seconds")
print("CSV files saved successfully!")
