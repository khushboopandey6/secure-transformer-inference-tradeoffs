import sys
import os
import numpy as np
import openfhe

from src.secure_inference.protocol import calculate_encrypted_logits

request_dir = sys.argv[1]

print("Server process started.")

# Read serialized request data
with open(os.path.join(request_dir, "context.bin"), "rb") as f:
    context_data = f.read()

with open(os.path.join(request_dir, "encrypted_input.bin"), "rb") as f:
    input_data = f.read()

with open(os.path.join(request_dir, "eval_sum_keys.bin"), "rb") as f:
    eval_keys_data = f.read()

# Restore the CKKS context
cc = openfhe.DeserializeCryptoContextString(
    context_data,
    openfhe.BINARY
)

# Restore evaluation keys
eval_sum_keys = openfhe.DeserializeEvalKeyMapString(
    eval_keys_data,
    openfhe.BINARY
)

key_tag = open(os.path.join(request_dir, "key_tag.txt")).read()

cc.InsertEvalSumKey(eval_sum_keys, key_tag)

# Restore encrypted input
encrypted_input = openfhe.DeserializeCiphertextString(
    input_data,
    openfhe.BINARY
)

# Load plaintext classifier weights and bias
model_data = np.load(os.path.join(request_dir, "model_data.npz"))
weights = model_data["W"]
bias = model_data["b"]

print("Server restored the request.")
print("Computing encrypted logits...")

encrypted_logits = calculate_encrypted_logits(
    cc,
    encrypted_input,
    weights,
    bias
)

# Serialize encrypted outputs
for index, logit in enumerate(encrypted_logits):
    serialized = openfhe.Serialize(
        logit,
        openfhe.BINARY
    )

    output_path = os.path.join(
        request_dir,
        f"encrypted_output_{index}.bin"
    )

    with open(output_path, "wb") as f:
        f.write(serialized)

print("Server computation completed.")
print("Encrypted outputs saved.")
