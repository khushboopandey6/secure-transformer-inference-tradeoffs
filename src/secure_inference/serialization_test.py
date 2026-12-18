import openfhe
import numpy as np

from src.secure_inference.protocol import (
    create_crypto_context,
    generate_keys,
    prepare_input,
    encrypt_input,
    calculate_encrypted_logits,
    decrypt_logits,
)

print("Loading classifier data...")

data = np.load(
    "dhruv-modules/experiments/ai_results/classifier_head_data.npz"
)

X = data["X"]
W = data["W"]
b = data["b"]
Y_plain = data["Y_plain"]

# Use one sample for the first test
sample = 0

# CLIENT: Create context and generate keys
print("\n1. Client: Creating CKKS context and keys...")

cc_client = create_crypto_context()
keys = generate_keys(cc_client)

key_tag = keys.secretKey.GetKeyTag()

# CLIENT: Encrypt the input
print("2. Client: Encrypting input...")

padded_input = prepare_input(X[sample])

encrypted_input = encrypt_input(
    cc_client,
    keys.publicKey,
    padded_input
)

# CLIENT: Serialize context, ciphertext and EvalSum keys
print("3. Client: Serializing data...")

serialized_context = openfhe.Serialize(
    cc_client,
    openfhe.BINARY
)

serialized_input = openfhe.Serialize(
    encrypted_input,
    openfhe.BINARY
)

eval_sum_map = cc_client.GetEvalSumKeyMap(key_tag)

serialized_eval_sum_keys = openfhe.Serialize(
    eval_sum_map,
    openfhe.BINARY
)

print("Serialized context:", len(serialized_context), "bytes")
print("Serialized input:", len(serialized_input), "bytes")
print("Serialized EvalSum keys:", len(serialized_eval_sum_keys), "bytes")

# SERVER: Reconstruct context and evaluation keys
print("\n4. Server: Deserializing received data...")

cc_server = openfhe.DeserializeCryptoContextString(
    serialized_context,
    openfhe.BINARY
)

server_eval_sum_map = openfhe.DeserializeEvalKeyMapString(
    serialized_eval_sum_keys,
    openfhe.BINARY
)

cc_server.InsertEvalSumKey(
    server_eval_sum_map,
    key_tag
)

server_encrypted_input = openfhe.DeserializeCiphertextString(
    serialized_input,
    openfhe.BINARY
)

print("Server successfully restored context, keys and ciphertext.")

# SERVER: Calculate encrypted logits
print("\n5. Server: Computing encrypted logits...")

server_logits = calculate_encrypted_logits(
    cc_server,
    server_encrypted_input,
    W,
    b
)

# SERVER: Serialize results
print("6. Server: Serializing encrypted results...")

serialized_logits = [
    openfhe.Serialize(logit, openfhe.BINARY)
    for logit in server_logits
]

# CLIENT: Deserialize results and decrypt
print("\n7. Client: Receiving and decrypting results...")

client_logits = [
    openfhe.DeserializeCiphertextString(
        item,
        openfhe.BINARY
    )
    for item in serialized_logits
]

decrypted_results = decrypt_logits(
    cc_client,
    keys.secretKey,
    client_logits
)

# Compare against plaintext result
expected = Y_plain[sample]

print("\nPlaintext logits:", expected)
print("Decrypted encrypted logits:", decrypted_results)

difference = np.abs(
    np.array(expected) - np.array(decrypted_results)
)

print("Maximum absolute error:", np.max(difference))
print("Serialization round trip:", "PASSED" if np.max(difference) < 1e-6 else "FAILED")

if np.max(difference) >= 1e-6:
    raise RuntimeError("Serialization test did not match plaintext results.")

print("\nOne-sample serialization test completed successfully!")
