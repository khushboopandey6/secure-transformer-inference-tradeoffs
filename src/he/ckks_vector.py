from openfhe import *


def main():
    # Set up CKKS
    params = CCParamsCKKSRNS()
    params.SetMultiplicativeDepth(2)
    params.SetScalingModSize(50)

    cc = GenCryptoContext(params)

    cc.Enable(PKESchemeFeature.PKE)
    cc.Enable(PKESchemeFeature.KEYSWITCH)
    cc.Enable(PKESchemeFeature.LEVELEDSHE)

    # Generate keys
    keys = cc.KeyGen()
    cc.EvalMultKeyGen(keys.secretKey)

    # Create two input vectors
    vector_a = [1.0, 2.0, 3.0, 4.0]
    vector_b = [5.0, 6.0, 7.0, 8.0]

    # Convert vectors into CKKS plaintexts
    plaintext_a = cc.MakeCKKSPackedPlaintext(vector_a)
    plaintext_b = cc.MakeCKKSPackedPlaintext(vector_b)

    # Encrypt both vectors
    encrypted_a = cc.Encrypt(keys.publicKey, plaintext_a)
    encrypted_b = cc.Encrypt(keys.publicKey, plaintext_b)

    # Add the encrypted vectors
    encrypted_sum = cc.EvalAdd(encrypted_a, encrypted_b)

    # Multiply the encrypted vectors element by element
    encrypted_product = cc.EvalMult(encrypted_a, encrypted_b)

    # Decrypt the addition result
    decrypted_sum = cc.Decrypt(encrypted_sum, keys.secretKey)
    decrypted_sum.SetLength(4)

    # Decrypt the multiplication result
    decrypted_product = cc.Decrypt(encrypted_product, keys.secretKey)
    decrypted_product.SetLength(4)

    result_sum = decrypted_sum.GetCKKSPackedValue()
    result_product = decrypted_product.GetCKKSPackedValue()

    print("CKKS Encrypted Vector Operations")
    print("--------------------------------")
    print("Vector A:", vector_a)
    print("Vector B:", vector_b)
    print("Addition result:", [round(x.real, 6) for x in result_sum])
    print("Multiplication result:", [round(x.real, 6) for x in result_product])


if __name__ == "__main__":
    main()
