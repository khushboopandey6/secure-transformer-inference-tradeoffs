import csv

# These are the existing experiment files
precision_file = "experiments/he_results/ckks_precision_summary.csv"
scaling_file = "experiments/he_results/ckks_matrix_scaling.csv"

# This is where we will save the combined results
output_file = "experiments/module_6_evaluation/parameter_comparison.csv"

# Open the output file
with open(output_file, "w", newline="") as file:
    writer = csv.writer(file)

    # Write the column names
    writer.writerow([
        "experiment",
        "parameter",
        "parameter_value",
        "computation_time_seconds",
        "average_numerical_error",
        "maximum_numerical_error",
        "mean_of_per_run_maxima",
        "ring_dimension",
        "security_level"
    ])

    # Read the precision experiment results
    with open(precision_file, "r") as input_file:
        reader = csv.DictReader(input_file)

        for row in reader:
            writer.writerow([
                "CKKS Precision",
                "Scaling Modulus Size",
                row["Scaling_Modulus_Size"],
                row["Encrypted_Computation_s_Average"],
                row["Average_Numerical_Error_Average"],
                "",  # The precision summary averages five per-run maxima.
                row["Maximum_Numerical_Error_Average"],
                row["Ring_Dimension"],
                row["Security_Level"]
            ])

    # Read the matrix scaling experiment results
    with open(scaling_file, "r") as input_file:
        reader = csv.DictReader(input_file)

        for row in reader:
            writer.writerow([
                "Matrix Scaling",
                "Matrix Size",
                row["Matrix_Size"],
                row["Encrypted_Computation_s"],
                row["Average_Numerical_Error"],
                row["Maximum_Numerical_Error"],
                "",  # One matrix scaling run per size.
                row["Ring_Dimension"],
                row["Security_Level"]
            ])

print("Parameter comparison completed!")
print("Results saved to:", output_file)
