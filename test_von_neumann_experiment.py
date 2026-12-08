import csv
from pathlib import Path

from src.quantum_simulator import simulate_measurements
from src.postprocessing import von_neumann_extract
from src.evaluation import evaluate_bitstream

from test.test_randomness_extended import (
    frequency_test,
    runs_test
)

N_BITS = 100_000
SEED = 42

PROBABILITIES = [
    0.1, 0.3, 0.4, 0.5,
    0.6, 0.7, 0.8, 0.9,
    0.0, 1.0
]

Path("test_results").mkdir(exist_ok=True)

results = []

for p in PROBABILITIES:

    raw_bits = simulate_measurements(
        n_bits=N_BITS,
        p_one=p,
        seed=SEED
    )

    processed_bits = von_neumann_extract(raw_bits)

    raw_stats = evaluate_bitstream(raw_bits)

    processed_stats = (
        evaluate_bitstream(processed_bits)
        if len(processed_bits) > 0 else {}
    )

    retention = len(processed_bits) / N_BITS * 100

    expected_retention = p * (1 - p) * 100

    result = {
        "p_one_input": p,
        "seed": SEED,
        "raw_bits": N_BITS,
        "processed_bits": len(processed_bits),

        "raw_p_one": raw_stats["p_one"],
        "processed_p_one": processed_stats.get("p_one"),

        "raw_entropy": raw_stats["shannon_entropy"],
        "processed_entropy": processed_stats.get(
            "shannon_entropy"
        ),

        "raw_min_entropy": raw_stats[
            "estimated_min_entropy"
        ],
        "processed_min_entropy": processed_stats.get(
            "estimated_min_entropy"
        ),

        "raw_correlation": raw_stats[
            "adjacent_correlation"
        ],
        "processed_correlation": processed_stats.get(
            "adjacent_correlation"
        ),

        "raw_frequency": frequency_test(raw_bits),
        "raw_runs": runs_test(raw_bits),

        "processed_frequency": (
            frequency_test(processed_bits)
            if len(processed_bits) > 0 else None
        ),

        "processed_runs": (
            runs_test(processed_bits)
            if len(processed_bits) > 0 else None
        ),

        "retention_percent": retention,
        "expected_retention_percent": expected_retention
    }

    results.append(result)

    print("=" * 60)
    print(f"Input probability : {p}")
    print(f"Raw bits          : {N_BITS}")
    print(f"Processed bits    : {len(processed_bits)}")
    print(f"Raw P(1)          : {raw_stats['p_one']:.6f}")
    print(
        "Processed P(1)    :",
        processed_stats.get("p_one", "N/A")
    )
    print(
        f"Raw entropy       : "
        f"{raw_stats['shannon_entropy']:.6f}"
    )
    print(
        "Processed entropy :",
        processed_stats.get("shannon_entropy", "N/A")
    )
    print(f"Retention         : {retention:.3f}%")
    print(f"Expected retention: {expected_retention:.3f}%")

with open(
    "test_results/von_neumann_results.csv",
    "w",
    newline=""
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=results[0].keys()
    )

    writer.writeheader()
    writer.writerows(results)

print("=" * 60)
print("EXPERIMENT COMPLETED")
print("Total experiments:", len(results))
print("Saved: test_results/von_neumann_results.csv")