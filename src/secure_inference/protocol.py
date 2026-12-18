import openfhe
import numpy as np

# Number of slots used for our classifier input
SLOT_COUNT = 1024

# Original input has 768 features
INPUT_SIZE = 768


def create_crypto_context():
    # Set up the CKKS encryption parameters
    params = openfhe.CCParamsCKKSRNS()
    params.SetMultiplicativeDepth(2)
    params.SetScalingModSize(50)

    cc = openfhe.GenCryptoContext(params)

    # Enable the features needed for our calculations
    cc.Enable(openfhe.PKESchemeFeature.PKE)
    cc.Enable(openfhe.PKESchemeFeature.KEYSWITCH)
    cc.Enable(openfhe.PKESchemeFeature.LEVELEDSHE)
    cc.Enable(openfhe.PKESchemeFeature.ADVANCEDSHE)

    return cc


def generate_keys(cc):
    # Generate the public and secret keys
    keys = cc.KeyGen()

    # Generate extra keys for multiplication and summation
    cc.EvalMultKeyGen(keys.secretKey)
    cc.EvalSumKeyGen(keys.secretKey)

    return keys


def prepare_input(values):
    # Add zeros so that 768 values fit into 1024 slots
    padded_values = np.zeros(SLOT_COUNT)
    padded_values[:INPUT_SIZE] = values

    return padded_values.tolist()


def encrypt_input(cc, public_key, values):
    # Convert the input values into CKKS plaintext
    plaintext = cc.MakeCKKSPackedPlaintext(values)

    # Encrypt the input
    encrypted = cc.Encrypt(public_key, plaintext)

    return encrypted


def calculate_encrypted_logits(cc, encrypted_x, weights, bias):
    # Calculate the two classifier outputs
    encrypted_logits = []

    for j in range(weights.shape[1]):

        # Prepare the weights for one output
        weight_values = np.zeros(SLOT_COUNT)
        weight_values[:INPUT_SIZE] = weights[:, j]

        plaintext_weights = cc.MakeCKKSPackedPlaintext(
            weight_values.tolist()
        )

        # Multiply encrypted input with plaintext weights
        encrypted_product = cc.EvalMult(
            encrypted_x,
            plaintext_weights
        )

        # Add all the multiplied values
        encrypted_sum = cc.EvalSum(
            encrypted_product,
            SLOT_COUNT
        )

        # Add the bias value
        bias_values = np.full(SLOT_COUNT, bias[j])

        plaintext_bias = cc.MakeCKKSPackedPlaintext(
            bias_values.tolist()
        )

        encrypted_logit = cc.EvalAdd(
            encrypted_sum,
            plaintext_bias
        )

        encrypted_logits.append(encrypted_logit)

    return encrypted_logits


def decrypt_logits(cc, secret_key, encrypted_logits):
    # Decrypt the two output values
    results = []

    for encrypted_logit in encrypted_logits:

        decrypted = cc.Decrypt(
            encrypted_logit,
            secret_key
        )

        decrypted.SetLength(1)

        value = decrypted.GetCKKSPackedValue()[0].real
        results.append(value)

    return results


def get_ciphertext_size(ciphertext):
    # Measure the serialized ciphertext size in bytes
    serialized = openfhe.Serialize(
        ciphertext,
        openfhe.BINARY
    )

    return len(serialized)
