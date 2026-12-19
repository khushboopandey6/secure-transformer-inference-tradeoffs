import numpy as np
import time
import csv

# Load the classifier data
data = np.load("dhruv-modules/experiments/ai_results/classifier_head_data.npz")

X = data["X"]
W = data["W"]
b = data["b"]

# Count the samples
number_of_samples = len(X)

# Run once before measuring time
for i in range(number_of_samples):
    Y = X[i] @ W + b

# Repeat the experiment 100 times
number_of_runs = 100
total_time = 0

for run in range(number_of_runs):

    start_time = time.time()

    # Calculate the output for each sample separately
    for i in range(number_of_samples):
        Y = X[i] @ W + b

    end_time = time.time()

    total_time = total_time + (end_time - start_time)

# Calculate average time
average_run_time = total_time / number_of_runs

# Calculate average time for one sample
average_sample_time = average_run_time / number_of_samples

# Save the results
output_file = "experiments/module_6_evaluation/plaintext_performance.csv"

with open(output_file, "w", newline="") as file:
    writer = csv.writer(file)

    writer.writerow([
        "number_of_samples",
        "number_of_runs",
        "average_run_time_seconds",
        "average_time_per_sample_seconds"
    ])

    writer.writerow([
        number_of_samples,
        number_of_runs,
        average_run_time,
        average_sample_time
    ])

print("Plaintext performance measurement completed!")
print("Number of samples:", number_of_samples)
print("Number of runs:", number_of_runs)
print("Average time for all samples:", average_run_time, "seconds")
print("Average time per sample:", average_sample_time, "seconds")
print("Results saved to:", output_file)
