"""Load SST-2 (from the GLUE benchmark) for the plaintext baseline.

We use the VALIDATION split (872 labelled sentences). The GLUE test split has
hidden labels (-1), so it cannot be used to measure accuracy.
"""

from datasets import load_dataset


def load_sst2(split="validation", limit=None):
    """Return the SST-2 split as a Hugging Face Dataset.

    Columns: sentence (str), label (0 = negative, 1 = positive), idx (int).
    """
    # GLUE now lives under the "nyu-mll" namespace on the Hugging Face Hub.
    # The old short name "glue" is kept as a fallback for older library versions.
    dataset = None
    last_error = None
    for dataset_id in ("nyu-mll/glue", "glue"):
        try:
            dataset = load_dataset(dataset_id, "sst2", split=split)
            break
        except Exception as error:  # try the next name
            last_error = error
    if dataset is None:
        raise last_error

    if limit is not None:
        dataset = dataset.select(range(min(limit, len(dataset))))

    return dataset


if __name__ == "__main__":
    data = load_sst2()
    print(f"Examples: {len(data)}")
    print(f"Columns : {data.column_names}")

    for i in range(3):
        print(data[i])
