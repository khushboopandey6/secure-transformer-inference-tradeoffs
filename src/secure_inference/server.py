from src.secure_inference.protocol import calculate_encrypted_logits


def process_request(cc, encrypted_x, weights, bias):
    # Calculate the outputs without decrypting the input
    encrypted_logits = calculate_encrypted_logits(
        cc,
        encrypted_x,
        weights,
        bias
    )

    # Send the encrypted results back
    return encrypted_logits
