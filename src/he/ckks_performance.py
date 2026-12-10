from openfhe import *
import time
import csv
import os


def main():
    # Set up CKKS parameters
    params = CCParamsCKKSRNS()
    params.SetMultiplicativeDepth(2)
    params.SetScalingModSize(50)

    cc = GenCryptoContext(params)

    ring_dimension = cc.GetRingDimension()
    security_level = str(params.GetSecurityLevel())

    print("Ring Dimension:", ring_dimension)
    print("Security Level:", security_level)

    cc.Enable(PKESchemeFeature.PKE)
    cc.Enable(PKESchemeFeature.KEYSWITCH)
    cc.Enable(PKESchemeFeature.LEVELEDSHE)

    # Generate keys
    keys = cc.KeyGen()
    cc.EvalMultKeyGen(keys.secretKey)

    results = []

    # Run the experiment 10 times
    for i in range(10):
        num1 = cc.MakeCKKSPackedPlaintext([5.0])
        num2 = cc.MakeCKKSPackedPlaintext([3.0])

        # Encrypt both numbers
        start = time.perf_counter()
        encrypted_num1 = cc.Encrypt(keys.publicKey, num1)
        encrypted_num2 = cc.Encrypt(keys.publicKey, num2)
        encryption_time = time.perf_counter() - start

        # Multiply encrypted numbers
        start = time.perf_counter()
        encrypted_result = cc.EvalMult(encrypted_num1, encrypted_num2)
        computation_time = time.perf_counter() - start

        # Decrypt the result
        start = time.perf_counter()
        decrypted = cc.Decrypt(encrypted_result, keys.secretKey)
        decrypted.SetLength(1)
        final_value = decrypted.GetCKKSPackedValue()[0].real
        decryption_time = time.perf_counter() - start

        error = abs(final_value - 15.0)

        results.append([
            i + 1,
            encryption_time,
            computation_time,
            decryption_time,
            final_value,
            error,
            ring_dimension,
            security_level
        ])

        print(f"Run {i + 1}: Result = {final_value:.10f}")

    # Create the results folder
    os.makedirs("experiments/he_results", exist_ok=True)

    # Save all results in a CSV file
    with open("experiments/he_results/ckks_results.csv",
              "w", newline="") as file:

        writer = csv.writer(file)

        writer.writerow([
            "Run",
            "Encryption_Time",
            "Computation_Time",
            "Decryption_Time",
            "Decrypted_Result",
            "Numerical_Error",
            "Ring_Dimension",
            "Security_Level"
        ])

        writer.writerows(results)

    # Calculate averages
    print("\nAverage Performance Results")
    print("---------------------------")

    for index, name in [
        (1, "Encryption"),
        (2, "Computation"),
        (3, "Decryption"),
        (5, "Numerical Error")
    ]:
        average = sum(row[index] for row in results) / len(results)
        print(f"{name}: {average:.10f}")

    print("\nCSV file saved successfully!")


if __name__ == "__main__":
    main()
