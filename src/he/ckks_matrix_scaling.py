from openfhe import *
import time
import csv
import os


# Make two matrices of the given size
def create_matrices(n):

    matrix_a = []
    matrix_b = []

    for i in range(n):
        row_a = []
        row_b = []

        for j in range(n):
            row_a.append(float(i + j + 1))
            row_b.append(float(i * 2 + j + 1))

        matrix_a.append(row_a)
        matrix_b.append(row_b)

    return matrix_a, matrix_b


# Multiply two normal matrices
def plaintext_multiply(a, b):

    n = len(a)
    result = []

    for i in range(n):
        row = []

        for j in range(n):
            total = 0.0

            for k in range(n):
                total = total + a[i][k] * b[k][j]

            row.append(total)

        result.append(row)

    return result


# Encrypt each number in the matrix
def encrypt_matrix(cc, public_key, matrix):

    encrypted_matrix = []

    for row in matrix:
        encrypted_row = []

        for number in row:
            plain_text = cc.MakeCKKSPackedPlaintext([number])
            encrypted_number = cc.Encrypt(public_key, plain_text)

            encrypted_row.append(encrypted_number)

        encrypted_matrix.append(encrypted_row)

    return encrypted_matrix


# Multiply two encrypted matrices
def encrypted_multiply(cc, encrypted_a, encrypted_b):

    n = len(encrypted_a)
    result = []

    for i in range(n):
        row = []

        for j in range(n):

            # Multiply the first pair of encrypted numbers
            total = cc.EvalMult(
                encrypted_a[i][0],
                encrypted_b[0][j]
            )

            # Multiply and add the remaining numbers
            for k in range(1, n):

                product = cc.EvalMult(
                    encrypted_a[i][k],
                    encrypted_b[k][j]
                )

                total = cc.EvalAdd(total, product)

            row.append(total)

        result.append(row)

    return result


# Decrypt the final answer
def decrypt_matrix(cc, secret_key, encrypted_matrix):

    n = len(encrypted_matrix)
    result = []

    for i in range(n):
        row = []

        for j in range(n):

            plain_text = cc.Decrypt(
                encrypted_matrix[i][j],
                secret_key
            )

            plain_text.SetLength(1)

            number = plain_text.GetCKKSPackedValue()[0].real

            row.append(number)

        result.append(row)

    return result


def main():

    # Test 4x4 and 8x8 matrices
    matrix_sizes = [4, 8]

    # Set up CKKS
    params = CCParamsCKKSRNS()
    params.SetMultiplicativeDepth(2)
    params.SetScalingModSize(50)

    cc = GenCryptoContext(params)

    # Get the CKKS configuration
    ring_dimension = cc.GetRingDimension()
    security_level = str(params.GetSecurityLevel())

    print("Ring Dimension:", ring_dimension)
    print("Security Level:", security_level)

    cc.Enable(PKESchemeFeature.PKE)
    cc.Enable(PKESchemeFeature.KEYSWITCH)
    cc.Enable(PKESchemeFeature.LEVELEDSHE)

    # Generate keys
    print("Generating CKKS keys...")

    start = time.perf_counter()

    keys = cc.KeyGen()
    cc.EvalMultKeyGen(keys.secretKey)

    keygen_time = time.perf_counter() - start

    print("Key generation time:", round(keygen_time, 6), "seconds")

    results = []

    # Test both matrix sizes
    for n in matrix_sizes:

        print("\n" + "=" * 40)
        print("Testing", n, "x", n, "matrix")
        print("=" * 40)

        matrix_a, matrix_b = create_matrices(n)

        # Multiply the normal matrices
        start = time.perf_counter()

        normal_result = plaintext_multiply(matrix_a, matrix_b)

        plain_time = time.perf_counter() - start

        # Encrypt both matrices
        start = time.perf_counter()

        encrypted_a = encrypt_matrix(
            cc, keys.publicKey, matrix_a
        )

        encrypted_b = encrypt_matrix(
            cc, keys.publicKey, matrix_b
        )

        encryption_time = time.perf_counter() - start

        # Multiply the encrypted matrices
        start = time.perf_counter()

        encrypted_result = encrypted_multiply(
            cc, encrypted_a, encrypted_b
        )

        compute_time = time.perf_counter() - start

        # Decrypt the result
        start = time.perf_counter()

        final_result = decrypt_matrix(
            cc, keys.secretKey, encrypted_result
        )

        decrypt_time = time.perf_counter() - start

        # Compare normal and decrypted results
        errors = []

        for i in range(n):
            for j in range(n):

                difference = abs(
                    normal_result[i][j] - final_result[i][j]
                )

                errors.append(difference)

        average_error = sum(errors) / len(errors)
        maximum_error = max(errors)

        # Print the results
        print("Matrix size:", n, "x", n)
        print("Normal computation:", round(plain_time, 6), "seconds")
        print("Encryption:", round(encryption_time, 6), "seconds")
        print("Encrypted computation:", round(compute_time, 6), "seconds")
        print("Decryption:", round(decrypt_time, 6), "seconds")

        print("Average error:", "{:.12e}".format(average_error))
        print("Maximum error:", "{:.12e}".format(maximum_error))

        print("\nNormal result (first two rows):")

        for row in normal_result[:2]:
            print(row[:2], "...")

        print("\nDecrypted result (first two rows):")

        for row in final_result[:2]:
            print([round(x, 8) for x in row[:2]], "...")

        # Save the results for this matrix size
        results.append({
            "Matrix_Size": str(n) + "x" + str(n),
            "Key_Generation_s": keygen_time,
            "Plaintext_Computation_s": plain_time,
            "Encryption_s": encryption_time,
            "Encrypted_Computation_s": compute_time,
            "Decryption_s": decrypt_time,
            "Average_Numerical_Error": average_error,
            "Maximum_Numerical_Error": maximum_error,
            "Ring_Dimension": ring_dimension,
            "Security_Level": security_level
        })

    # Save results in a CSV file
    output_dir = "experiments/he_results"
    os.makedirs(output_dir, exist_ok=True)

    output_file = output_dir + "/ckks_matrix_scaling.csv"

    with open(output_file, "w", newline="") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=results[0].keys()
        )

        writer.writeheader()
        writer.writerows(results)

    print("\n========================================")
    print("MATRIX SCALING EXPERIMENT COMPLETED")
    print("========================================")

    print("Results saved in:", output_file)


# Run the program
if __name__ == "__main__":
    main()
