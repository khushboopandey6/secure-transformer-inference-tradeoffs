from openfhe import *
import time
import csv
import os
import statistics


def plaintext_multiply(a, b):
    """Perform normal 2x2 matrix multiplication."""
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


def encrypted_multiply(cc, public_key, secret_key, matrix_a, matrix_b):
    """Encrypt matrices, multiply them using CKKS, and decrypt the result."""

    # Encrypt matrix A and matrix B
    encrypted_a = []
    encrypted_b = []

    start = time.perf_counter()

    for row in matrix_a:
        encrypted_row = []

        for value in row:
            plaintext = cc.MakeCKKSPackedPlaintext([value])
            encrypted_row.append(cc.Encrypt(public_key, plaintext))

        encrypted_a.append(encrypted_row)

    for row in matrix_b:
        encrypted_row = []

        for value in row:
            plaintext = cc.MakeCKKSPackedPlaintext([value])
            encrypted_row.append(cc.Encrypt(public_key, plaintext))

        encrypted_b.append(encrypted_row)

    encryption_time = time.perf_counter() - start

    # Perform encrypted matrix multiplication
    start = time.perf_counter()

    encrypted_result = []

    for i in range(2):
        result_row = []

        for j in range(2):
            first = cc.EvalMult(
                encrypted_a[i][0],
                encrypted_b[0][j]
            )

            second = cc.EvalMult(
                encrypted_a[i][1],
                encrypted_b[1][j]
            )

            total = cc.EvalAdd(first, second)
            result_row.append(total)

        encrypted_result.append(result_row)

    computation_time = time.perf_counter() - start

    # Decrypt the encrypted result
    start = time.perf_counter()

    decrypted_result = []

    for i in range(2):
        row = []

        for j in range(2):
            decrypted = cc.Decrypt(
                encrypted_result[i][j],
                secret_key
            )

            decrypted.SetLength(1)

            value = decrypted.GetCKKSPackedValue()[0].real
            row.append(value)

        decrypted_result.append(row)

    decryption_time = time.perf_counter() - start

    return (
        decrypted_result,
        encryption_time,
        computation_time,
        decryption_time
    )


def main():

    number_of_runs = 10

    matrix_a = [
        [1.0, 2.0],
        [3.0, 4.0]
    ]

    matrix_b = [
        [5.0, 6.0],
        [7.0, 8.0]
    ]

    # Calculate normal plaintext result
    plain_result = plaintext_multiply(matrix_a, matrix_b)

    # Create CKKS context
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

    results = []

    print("Starting CKKS matrix multiplication benchmark")
    print(f"Total runs: {number_of_runs}")

    for run in range(1, number_of_runs + 1):

        print(f"\nRunning experiment {run}/{number_of_runs}")

        # Measure plaintext computation
        start = time.perf_counter()
        plain_result = plaintext_multiply(matrix_a, matrix_b)
        plaintext_time = time.perf_counter() - start

        # Measure key generation, including multiplication evaluation key
        start = time.perf_counter()

        keys = cc.KeyGen()
        cc.EvalMultKeyGen(keys.secretKey)

        keygen_time = time.perf_counter() - start

        # Keep the secret key with the client-side benchmark
        # and pass only the public key to encrypted computation.
        secret_key = keys.secretKey

        (
            decrypted_result,
            encryption_time,
            computation_time,
            decryption_time
        ) = encrypted_multiply(
            cc,
            keys.publicKey,
            keys.secretKey,
            matrix_a,
            matrix_b
        )

        # Calculate numerical error
        errors = []

        for i in range(2):
            for j in range(2):
                error = abs(
                    plain_result[i][j] - decrypted_result[i][j]
                )
                errors.append(error)

        average_error = sum(errors) / len(errors)

        results.append({
            "Run": run,
            "Plaintext_Computation_s": plaintext_time,
            "Key_Generation_s": keygen_time,
            "Encryption_s": encryption_time,
            "Encrypted_Computation_s": computation_time,
            "Decryption_s": decryption_time,
            "Average_Numerical_Error": average_error,
            "Ring_Dimension": ring_dimension,
            "Security_Level": security_level
        })

        print("Decrypted result:", decrypted_result)
        print(f"Average numerical error: {average_error:.12e}")

    # Create output directory
    output_dir = "experiments/he_results"
    os.makedirs(output_dir, exist_ok=True)

    # Save individual run results
    raw_file = os.path.join(
        output_dir,
        "ckks_matrix_performance.csv"
    )

    fieldnames = list(results[0].keys())

    with open(raw_file, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    # Calculate average and standard deviation
    metrics = [
        name for name in fieldnames
        if name not in ("Run", "Ring_Dimension", "Security_Level")
    ]

    summary_file = os.path.join(
        output_dir,
        "ckks_matrix_performance_summary.csv"
    )

    print("\n========== BENCHMARK SUMMARY ==========")

    with open(summary_file, "w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            "Metric",
            "Average",
            "Standard_Deviation",
            "Ring_Dimension",
            "Security_Level"
        ])

        for metric in metrics:

            values = [result[metric] for result in results]

            average = statistics.mean(values)
            std_dev = statistics.stdev(values)

            writer.writerow([
                metric,
                average,
                std_dev,
                ring_dimension,
                security_level
            ])

            print(
                f"{metric}: "
                f"Average = {average:.8f}, "
                f"Std Dev = {std_dev:.8f}"
            )

    print("\nPlaintext matrix result:", plain_result)
    print("\nIndividual results saved to:", raw_file)
    print("Summary saved to:", summary_file)
    print("\nBenchmark completed successfully!")


if __name__ == "__main__":
    main()
