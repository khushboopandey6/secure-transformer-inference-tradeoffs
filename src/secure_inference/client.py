import numpy as np

from src.secure_inference.protocol import (
    create_crypto_context,
    generate_keys,
    prepare_input,
    encrypt_input,
    decrypt_logits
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
cc = create_crypto_context()
keys = generate_keys(cc)


# Store all decrypted results
all_results = []


# Process every input
for i in range(len(X)):

    # Select one input
    x = X[i]

    # Encrypt the input
    padded_x = prepare_input(x)

    encrypted_x = encrypt_input(
        cc,
        keys.publicKey,
        padded_x
    )

    # Send encrypted input to the server
    encrypted_logits = process_request(
        cc,
        encrypted_x,
        W,
        b
    )

    # Decrypt the server's response
    results = decrypt_logits(
        cc,
        keys.secretKey,
        encrypted_logits
    )

    all_results.append(results)

    # Show progress after every 100 samples
    if (i + 1) % 100 == 0:
        print("Processed", i + 1, "samples")


# Convert results into a NumPy array
all_results = np.array(all_results)


# Add sample numbers
sample_indices = np.arange(len(X))

output_data = np.column_stack((
    sample_indices,
    all_results
))


# Save results to CSV
np.savetxt(
    "experiments/secure_inference/decrypted_logits.csv",
    output_data,
    delimiter=",",
    header="sample_index,logit_0,logit_1",
    comments="",
    fmt=["%d", "%.12f", "%.12f"]
)


# Compare encrypted and plaintext results
errors = np.abs(all_results - Y_plain)

print("\nAll samples processed!")
print("Total samples:", len(all_results))
print("Results shape:", all_results.shape)
print("Mean absolute error:", np.mean(errors))
print("Maximum absolute error:", np.max(errors))
print("CSV saved successfully!")
