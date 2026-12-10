from openfhe import *

import time
import csv
import os
import statistics


# Make two 4x4 matrices

def create_matrices():

    matrix_a = []
    matrix_b = []

    for i in range(4):

        row_a = []
        row_b = []

        for j in range(4):

            row_a.append(float(i + j + 1))
            row_b.append(float(i * 2 + j + 1))

        matrix_a.append(row_a)
        matrix_b.append(row_b)

    return matrix_a, matrix_b


# Multiply two normal matrices

def plaintext_multiply(a, b):

    result = []

    for i in range(4):

        row = []

        for j in range(4):

            total = 0.0

            for k in range(4):

                total = total + a[i][k] * b[k][j]

            row.append(total)

        result.append(row)

    return result


# Encrypt each number in a matrix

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

    result = []

    for i in range(4):

        row = []

        for j in range(4):

            total = cc.EvalMult(
                encrypted_a[i][0],
                encrypted_b[0][j]
            )

            for k in range(1, 4):

                product = cc.EvalMult(
                    encrypted_a[i][k],
                    encrypted_b[k][j]
                )

                total = cc.EvalAdd(total, product)

            row.append(total)

        result.append(row)

    return result


# Decrypt the final result

def decrypt_matrix(cc, secret_key, encrypted_matrix):

    result = []

    for i in range(4):

        row = []

        for j in range(4):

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

    # Test three CKKS scaling sizes

    scaling_sizes = [40, 50, 55]

    # Run every configuration five times

    number_of_runs = 5

    matrix_a, matrix_b = create_matrices()

    normal_result = plaintext_multiply(matrix_a, matrix_b)

    results = []

    for scaling_size in scaling_sizes:

        print("\n" + "=" * 45)

        print("Testing scaling modulus size:", scaling_size)

        print("=" * 45)

        for run in range(1, number_of_runs + 1):

            print("\nRun", run, "of", number_of_runs)

            # Set up CKKS

            params = CCParamsCKKSRNS()

            params.SetMultiplicativeDepth(2)

            params.SetScalingModSize(scaling_size)

            cc = GenCryptoContext(params)

            # Get the CKKS configuration
            ring_dimension = cc.GetRingDimension()
            security_level = str(params.GetSecurityLevel())

            print("Ring Dimension:", ring_dimension)
            print("Security Level:", security_level)

            cc.Enable(PKESchemeFeature.PKE)

            cc.Enable(PKESchemeFeature.KEYSWITCH)

            cc.Enable(PKESchemeFeature.LEVELEDSHE)

            # Generate fresh keys for this run

            print("Generating keys...")

            start = time.perf_counter()

            keys = cc.KeyGen()

            cc.EvalMultKeyGen(keys.secretKey)

            keygen_time = time.perf_counter() - start

            # Encrypt both matrices

            start = time.perf_counter()

            encrypted_a = encrypt_matrix(
                cc, keys.publicKey, matrix_a
            )

            encrypted_b = encrypt_matrix(
                cc, keys.publicKey, matrix_b
            )

            encryption_time = time.perf_counter() - start

            # Multiply encrypted matrices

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

            # Calculate numerical error

            errors = []

            for i in range(4):

                for j in range(4):

                    difference = abs(
                        normal_result[i][j] - final_result[i][j]
                    )

                    errors.append(difference)

            average_error = sum(errors) / len(errors)

            maximum_error = max(errors)

            # Print this run's results

            print("Key generation:", round(keygen_time, 6), "seconds")

            print("Encryption:", round(encryption_time, 6), "seconds")

            print("Encrypted computation:", round(compute_time, 6), "seconds")

            print("Decryption:", round(decrypt_time, 6), "seconds")

            print(
                "Average numerical error:",
                "{:.12e}".format(average_error)
            )

            print(
                "Maximum numerical error:",
                "{:.12e}".format(maximum_error)
            )

            # Save this run's results

            results.append({

                "Scaling_Modulus_Size": scaling_size,

                "Run": run,

                "Key_Generation_s": keygen_time,

                "Encryption_s": encryption_time,

                "Encrypted_Computation_s": compute_time,

                "Decryption_s": decrypt_time,

                "Average_Numerical_Error": average_error,

                "Maximum_Numerical_Error": maximum_error,
                "Ring_Dimension": ring_dimension,
                "Security_Level": security_level

            })

    # Create the output folder

    output_dir = "experiments/he_results"

    os.makedirs(output_dir, exist_ok=True)

    # Save individual run results

    raw_file = output_dir + "/ckks_precision_results.csv"

    with open(raw_file, "w", newline="") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=results[0].keys()
        )

        writer.writeheader()

        writer.writerows(results)

    # Calculate average and standard deviation

    metrics = [
        "Key_Generation_s",
        "Encryption_s",
        "Encrypted_Computation_s",
        "Decryption_s",
        "Average_Numerical_Error",
        "Maximum_Numerical_Error"
    ]

    summary = []

    for scaling_size in scaling_sizes:

        current_runs = []

        for result in results:

            if result["Scaling_Modulus_Size"] == scaling_size:

                current_runs.append(result)

        summary_row = {
            "Scaling_Modulus_Size": scaling_size,
            "Ring_Dimension": current_runs[0]["Ring_Dimension"],
            "Security_Level": current_runs[0]["Security_Level"]
        }

        for metric in metrics:

            values = []

            for result in current_runs:

                values.append(result[metric])

            average = statistics.mean(values)

            standard_deviation = statistics.stdev(values)

            summary_row[metric + "_Average"] = average

            summary_row[metric + "_StdDev"] = standard_deviation

        summary.append(summary_row)

    # Save summary results

    summary_file = output_dir + "/ckks_precision_summary.csv"

    with open(summary_file, "w", newline="") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=summary[0].keys()
        )

        writer.writeheader()

        writer.writerows(summary)

    # Print final summary

    print("\n" + "=" * 45)

    print("CKKS PRECISION EXPERIMENT COMPLETED")

    print("=" * 45)

    print("Total runs:", len(results))

    print("Raw results saved in:", raw_file)

    print("Summary saved in:", summary_file)

    print("\nAverage results:")

    for row in summary:

        print("\nScaling modulus size:", row["Scaling_Modulus_Size"])

        for metric in metrics:

            print(
                metric,
                ":",
                round(row[metric + "_Average"], 8),
                "+/-",
                round(row[metric + "_StdDev"], 8)
            )


if __name__ == "__main__":

    main()
