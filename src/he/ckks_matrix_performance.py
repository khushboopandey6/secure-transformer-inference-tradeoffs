from openfhe import *
import time
import csv
import os


def plaintext_multiply(a, b):
    # Normal matrix multiplication
    result = []

    for i in range(2):
        row = []

        for j in range(2):
            value = (
                a[i][0] * b[0][j]
                + a[i][1] * b[1][j]
            )
            row.append(value)

        result.append(row)

    return result


def main():
    matrix_a = [
        [1.0, 2.0],
        [3.0, 4.0]
    ]

    matrix_b = [
        [5.0, 6.0],
        [7.0, 8.0]
    ]

    # Measure normal matrix multiplication
    start = time.perf_counter()
    plain_result = plaintext_multiply(matrix_a, matrix_b)
    plaintext_time = time.perf_counter() - start

    # Set up CKKS
    params = CCParamsCKKSRNS()
    params.SetMultiplicativeDepth(2)
    params.SetScalingModSize(50)

    cc = GenCryptoContext(params)
    cc.Enable(PKESchemeFeature.PKE)
    cc.Enable(PKESchemeFeature.KEYSWITCH)
    cc.Enable(PKESchemeFeature.LEVELEDSHE)

    # Measure key generation
    start = time.perf_counter()
    keys = cc.KeyGen()
    cc.EvalMultKeyGen(keys.secretKey)
    keygen_time = time.perf_counter() - start

    # Encrypt both matrices
    start = time.perf_counter()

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

    encryption_time = time.perf_counter() - start

    # Measure encrypted matrix multiplication
    start = time.perf_counter()

    encrypted_result = []

    for i in range(2):
        result_row = []

        for j in range(2):
            first = cc.EvalMult(encrypted_a[i][0], encrypted_b[0][j])
            second = cc.EvalMult(encrypted_a[i][1], encrypted_b[1][j])
            total = cc.EvalAdd(first, second)

            result_row.append(total)

        encrypted_result.append(result_row)

    computation_time = time.perf_counter() - start

    # Measure decryption
    start = time.perf_counter()

    decrypted_result = []

    for i in range(2):
        row = []

        for j in range(2):
            decrypted = cc.Decrypt(
                encrypted_result[i][j],
                keys.secretKey
            )

            decrypted.SetLength(1)
            value = decrypted.GetCKKSPackedValue()[0].real
            row.append(value)

        decrypted_result.append(row)

    decryption_time = time.perf_counter() - start

    # Calculate numerical error
    errors = []

    for i in range(2):
        for j in range(2):
            error = abs(plain_result[i][j] - decrypted_result[i][j])
            errors.append(error)

    average_error = sum(errors) / len(errors)

    # Display results
    print("Plaintext vs Encrypted Matrix Multiplication")
    print("--------------------------------------------")
    print("Plaintext result:", plain_result)
    print("Encrypted result:", decrypted_result)

    print(f"\nPlaintext computation: {plaintext_time:.8f} seconds")
    print(f"Key generation:       {keygen_time:.8f} seconds")
    print(f"Encryption:           {encryption_time:.8f} seconds")
    print(f"Encrypted computation: {computation_time:.8f} seconds")
    print(f"Decryption:            {decryption_time:.8f} seconds")
    print(f"Average numerical error: {average_error:.12e}")

    # Save results in CSV
    os.makedirs("experiments/he_results", exist_ok=True)

    with open(
        "experiments/he_results/ckks_matrix_performance.csv",
        "w",
        newline=""
    ) as file:
        writer = csv.writer(file)

        writer.writerow(["Metric", "Time_or_Error"])

        writer.writerow(["Plaintext_Computation", plaintext_time])
        writer.writerow(["Key_Generation", keygen_time])
        writer.writerow(["Encryption", encryption_time])
        writer.writerow(["Encrypted_Computation", computation_time])
        writer.writerow(["Decryption", decryption_time])
        writer.writerow(["Average_Numerical_Error", average_error])

    print("\nResults saved to experiments/he_results/ckks_matrix_performance.csv")


if __name__ == "__main__":
    main()
