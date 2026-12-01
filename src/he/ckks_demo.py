from openfhe import *


def main():
    # 1. Configure CKKS
    parameters = CCParamsCKKSRNS()
    parameters.SetMultiplicativeDepth(1)
    parameters.SetScalingModSize(50)

    # 2. Create cryptographic context
    cc = GenCryptoContext(parameters)

    # 3. Enable encryption and evaluation features
    cc.Enable(PKESchemeFeature.PKE)
    cc.Enable(PKESchemeFeature.KEYSWITCH)
    cc.Enable(PKESchemeFeature.LEVELEDSHE)

    # 4. Generate public and secret keys
    keys = cc.KeyGen()

    # 5. Prepare input numbers
    number_a = [5.0]
    number_b = [3.0]

    plaintext_a = cc.MakeCKKSPackedPlaintext(number_a)
    plaintext_b = cc.MakeCKKSPackedPlaintext(number_b)

    # 6. Encrypt both inputs
    ciphertext_a = cc.Encrypt(keys.publicKey, plaintext_a)
    ciphertext_b = cc.Encrypt(keys.publicKey, plaintext_b)

    # 7. Add the encrypted values
    encrypted_result = cc.EvalAdd(ciphertext_a, ciphertext_b)

    # 8. Decrypt the result
    decrypted_result = cc.Decrypt(
        encrypted_result,
        keys.secretKey
    )

    decrypted_result.SetLength(1)
    result = decrypted_result.GetCKKSPackedValue()

    # 9. Display results
    print("CKKS Homomorphic Addition")
    print("-------------------------")
    print("Input A: 5.0")
    print("Input B: 3.0")
    print("Operation: Encrypted addition")
    print("Decrypted result:", result[0])
    print("Expected result: 8.0")

    if abs(result[0].real - 8.0) < 0.001:
        print("TEST PASSED")
    else:
        print("TEST FAILED")


if __name__ == "__main__":
    main()
