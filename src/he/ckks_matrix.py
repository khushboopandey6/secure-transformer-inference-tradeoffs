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

    # Create two 2x2 matrices
    matrix_a = [
        [1.0, 2.0],
        [3.0, 4.0]
    ]

    matrix_b = [
        [5.0, 6.0],
        [7.0, 8.0]
    ]

    # Encrypt every element of both matrices
    encrypted_a = []
    encrypted_b = []

    for row in matrix_a:
        encrypted_row = []

        for value in row:
            plaintext = cc.MakeCKKSPackedPlaintext([value])
            encrypted_row.append(cc.Encrypt(keys.publicKey, plaintext))

        encrypted_a.append(encrypted_row)

    for row in matrix_b:
        encrypted_row = []

        for value in row:
            plaintext = cc.MakeCKKSPackedPlaintext([value])
            encrypted_row.append(cc.Encrypt(keys.publicKey, plaintext))

        encrypted_b.append(encrypted_row)

    # Calculate encrypted matrix multiplication
    encrypted_result = []

    for i in range(2):
        result_row = []

        for j in range(2):
            # Multiply the matching encrypted elements
            first = cc.EvalMult(encrypted_a[i][0], encrypted_b[0][j])
            second = cc.EvalMult(encrypted_a[i][1], encrypted_b[1][j])

            # Add the two encrypted products
            total = cc.EvalAdd(first, second)

            result_row.append(total)

        encrypted_result.append(result_row)

    # Decrypt the final matrix
    print("CKKS Encrypted Matrix Multiplication")
    print("------------------------------------")

    print("Matrix A:", matrix_a)
    print("Matrix B:", matrix_b)

    print("Result:")

    for i in range(2):
        output_row = []

        for j in range(2):
            decrypted = cc.Decrypt(
                encrypted_result[i][j],
                keys.secretKey
            )

            decrypted.SetLength(1)
            value = decrypted.GetCKKSPackedValue()[0].real

            output_row.append(round(value, 6))

        print(output_row)


if __name__ == "__main__":
    main()
