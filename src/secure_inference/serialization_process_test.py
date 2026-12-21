import os
import tempfile
import subprocess
import sys
import numpy as np
import openfhe

from src.secure_inference.protocol import (
    create_crypto_context,
    generate_keys,
    prepare_input,
    encrypt_input,
    decrypt_logits,
)

print("Loading classifier data...")

data = np.load(
    "experiments/ai_results/classifier_head_data.npz"
)

X = data["X"]
W = data["W"]
b = data["b"]
Y_plain = data["Y_plain"]

sample = 0

# CLIENT: Create context and keys
print("\n1. Client: Creating context and keys...")

cc = create_crypto_context()
keys = generate_keys(cc)
key_tag = keys.secretKey.GetKeyTag()

# CLIENT: Encrypt input
print("2. Client: Encrypting input...")

encrypted_input = encrypt_input(
    cc,
    keys.publicKey,
    prepare_input(X[sample])
)

# Create a temporary shared request directory
with tempfile.TemporaryDirectory(prefix="secure_request_") as request_dir:

    print("3. Client: Preparing serialized request...")

    # Serialize the context
    with open(os.path.join(request_dir, "context.bin"), "wb") as f:
        f.write(openfhe.Serialize(cc, openfhe.BINARY))

    # Serialize encrypted input
    with open(os.path.join(request_dir, "encrypted_input.bin"), "wb") as f:
        f.write(openfhe.Serialize(encrypted_input, openfhe.BINARY))

    # Serialize EvalSum keys
    eval_sum_map = cc.GetEvalSumKeyMap(key_tag)

    with open(os.path.join(request_dir, "eval_sum_keys.bin"), "wb") as f:
        f.write(openfhe.Serialize(eval_sum_map, openfhe.BINARY))

    # Save key tag
    with open(os.path.join(request_dir, "key_tag.txt"), "w") as f:
        f.write(key_tag)

    # Save model weights and bias
    np.savez(
        os.path.join(request_dir, "model_data.npz"),
        W=W,
        b=b
    )

    print("4. Client: Launching separate server process...")

    server_result = subprocess.run(
        [
            sys.executable,
            "-m",
            "src.secure_inference.serialization_server",
            request_dir
        ],
        capture_output=True,
        text=True
    )

    print("\nSERVER OUTPUT:")
    print(server_result.stdout)

    if server_result.returncode != 0:
        print("SERVER ERROR:")
        print(server_result.stderr)
        raise RuntimeError("Server process failed.")

    print("5. Client: Reading encrypted results...")

    encrypted_outputs = []

    for index in range(2):
        output_path = os.path.join(
            request_dir,
            f"encrypted_output_{index}.bin"
        )

        with open(output_path, "rb") as f:
            serialized = f.read()

        encrypted_outputs.append(
            openfhe.DeserializeCiphertextString(
                serialized,
                openfhe.BINARY
            )
        )

    print("6. Client: Decrypting returned results...")

    decrypted = decrypt_logits(
        cc,
        keys.secretKey,
        encrypted_outputs
    )

# Compare against plaintext
expected = Y_plain[sample]

difference = np.abs(
    np.array(expected) - np.array(decrypted)
)

print("\nPlaintext logits:", expected)
print("Decrypted logits:", decrypted)
print("Maximum absolute error:", np.max(difference))

if not np.isfinite(difference).all() or np.max(difference) >= 1e-6:
    raise RuntimeError("Separate-process logits are non-finite or differ by at least 1e-6.")

print("\nSeparate-process serialization test: PASSED")
