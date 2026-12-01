from openfhe import *


def main():
    # Configure CKKS
    parameters = CCParamsCKKSRNS()
    parameters.SetMultiplicativeDepth(2)
    parameters.SetScalingModSize(50)

    cc = GenCryptoContext(parameters)

    # Enable encryption and evaluation
    cc.Enable(PKESchemeFeature.PKE)
    cc.Enable(PKESchemeFeature.KEYSWITCH)
    cc.Enable(PKESchemeFeature.LEVELEDSHE)

    # Generate keys
    keys = cc.KeyGen()

    # Generate multiplication evaluation key
    cc.EvalMultKeyGen(keys.secretKey)

    # Input values
    a = cc.MakeCKKSPackedPlaintext([5.0])
    b = cc.MakeCKKSPackedPlaintext([3.0])

    # Encrypt
    encrypted_a = cc.Encrypt(keys.publicKey, a)
    encrypted_b = cc.Encrypt(keys.publicKey, b)

    # Multiply encrypted values
    encrypted_result = cc.EvalMult(encrypted_a, encrypted_b)

    # Decrypt
    decrypted = cc.Decrypt(encrypted_result, keys.secretKey)
    decrypted.SetLength(1)

    result = decrypted.GetCKKSPackedValue()[0].real

    print("CKKS Homomorphic Multiplication")
    print("--------------------------------")
    print("Input A: 5.0")
    print("Input B: 3.0")
    print("Decrypted result:", result)
    print("Expected result: 15.0")

    if abs(result - 15.0) < 0.001:
        print("TEST PASSED")
    else:
        print("TEST FAILED")


if __name__ == "__main__":
    main()
