import csv
import time
import statistics
from pathlib import Path

from src.quantum_simulator import simulate_measurements
from src.postprocessing import von_neumann_extract
from src.evaluation import evaluate_bitstream
from src.key_generator import generate_demo_key
from src.crypto_demo import encrypt_message, decrypt_message


BIT_SIZES = [
    1_000,
    10_000,
    100_000,
    1_000_000,
    5_000_000
]

PROBABILITIES = [0.5, 0.7, 0.9]

REPEAT = 10

MESSAGE = "QRNG AES-256 Performance Testing"

Path("test_results").mkdir(exist_ok=True)


def benchmark(n_bits, p_one, seed):

    total_start = time.perf_counter()

    # 1. Sinh bit
    start = time.perf_counter()

    raw = simulate_measurements(
        n_bits, p_one, seed
    )

    generation_time = time.perf_counter() - start

    # 2. Von Neumann
    start = time.perf_counter()

    processed = von_neumann_extract(raw)

    extraction_time = time.perf_counter() - start

    # 3. Danh gia thong ke
    start = time.perf_counter()

    raw_stats = evaluate_bitstream(raw)

    if len(processed) > 0:
        processed_stats = evaluate_bitstream(processed)

    evaluation_time = time.perf_counter() - start

    key_time = None
    encryption_time = None
    decryption_time = None
    aes_passed = False

    # 4. Sinh khoa AES-256
    if len(processed) >= 256:

        start = time.perf_counter()

        key = generate_demo_key(processed, 256)

        key_time = time.perf_counter() - start

        # 5. Ma hoa
        start = time.perf_counter()

        nonce, ciphertext = encrypt_message(
            key, MESSAGE
        )

        encryption_time = time.perf_counter() - start

        # 6. Giai ma
        start = time.perf_counter()

        decrypted = decrypt_message(
            key, nonce, ciphertext
        )

        decryption_time = time.perf_counter() - start

        aes_passed = decrypted == MESSAGE

    total_time = time.perf_counter() - total_start

    return {
        "n_bits": n_bits,
        "p_one": p_one,
        "seed": seed,
        "processed_bits": len(processed),
        "retention_percent": len(processed) / n_bits * 100,
        "generation_ms": generation_time * 1000,
        "extraction_ms": extraction_time * 1000,
        "evaluation_ms": evaluation_time * 1000,
        "key_generation_ms": (
            key_time * 1000
            if key_time is not None else None
        ),
        "encryption_ms": (
            encryption_time * 1000
            if encryption_time is not None else None
        ),
        "decryption_ms": (
            decryption_time * 1000
            if decryption_time is not None else None
        ),
        "total_ms": total_time * 1000,
        "throughput_bps": n_bits / generation_time,
        "aes_passed": aes_passed
    }


all_results = []
summary_results = []

for n_bits in BIT_SIZES:

    for p_one in PROBABILITIES:

        # Warm-up
        benchmark(n_bits, p_one, 0)

        group = []

        for i in range(REPEAT):

            result = benchmark(
                n_bits,
                p_one,
                seed=42 + i
            )

            group.append(result)
            all_results.append(result)

        summary = {
            "n_bits": n_bits,
            "p_one": p_one,
            "repeat": REPEAT
        }

        metrics = [
            "processed_bits",
            "retention_percent",
            "generation_ms",
            "extraction_ms",
            "evaluation_ms",
            "key_generation_ms",
            "encryption_ms",
            "decryption_ms",
            "total_ms",
            "throughput_bps"
        ]

        for metric in metrics:

            values = [
                row[metric]
                for row in group
                if row[metric] is not None
            ]

            summary[metric] = (
                statistics.mean(values)
                if values else None
            )

        summary["aes_success_count"] = sum(
            row["aes_passed"] for row in group
        )

        summary_results.append(summary)

        print("=" * 60)
        print(f"Input bits: {n_bits:,}")
        print(f"P(1): {p_one}")
        print(
            f"Avg generation: "
            f"{summary['generation_ms']:.4f} ms"
        )
        print(
            f"Avg extraction: "
            f"{summary['extraction_ms']:.4f} ms"
        )
        print(
            f"Avg total: "
            f"{summary['total_ms']:.4f} ms"
        )
        print(
            f"Throughput: "
            f"{summary['throughput_bps']:,.2f} bits/s"
        )
        print(
            f"AES success: "
            f"{summary['aes_success_count']}/{REPEAT}"
        )


def save_csv(filename, rows):

    with open(filename, "w", newline="") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=rows[0].keys()
        )

        writer.writeheader()
        writer.writerows(rows)


save_csv(
    "test_results/benchmark_raw.csv",
    all_results
)

save_csv(
    "test_results/benchmark_summary.csv",
    summary_results
)

print("=" * 60)
print("BENCHMARK COMPLETED")
print("Total measured runs:", len(all_results))
print("Total configurations:", len(summary_results))
print("Saved benchmark_raw.csv")
print("Saved benchmark_summary.csv")