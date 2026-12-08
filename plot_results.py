import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt


OUTPUT = Path("test_results/figures")
OUTPUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.size": 11,
    "axes.titlesize": 14,
    "axes.labelsize": 12,
    "figure.figsize": (9, 5.5),
    "figure.dpi": 150
})


def load_csv(filename):
    with open(filename, newline="") as f:
        return list(csv.DictReader(f))


def save_plot(filename):

    plt.tight_layout()

    plt.savefig(
        OUTPUT / filename,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print("Saved:", OUTPUT / filename)


def to_float(value):

    if value is None or value == "":
        return float("nan")

    return float(value)


vn = load_csv(
    "test_results/von_neumann_results.csv"
)

vn.sort(
    key=lambda row: float(row["p_one_input"])
)

p = [
    float(row["p_one_input"])
    for row in vn
]

benchmark = load_csv(
    "test_results/benchmark_summary.csv"
)


# FIGURE 1: BIT DISTRIBUTION

plt.figure()

plt.plot(
    p,
    [to_float(r["raw_p_one"]) for r in vn],
    "o-",
    label="Raw bitstream"
)

plt.plot(
    p,
    [to_float(r["processed_p_one"]) for r in vn],
    "s-",
    label="Processed bitstream"
)

plt.axhline(
    0.5,
    linestyle="--",
    color="gray",
    label="Ideal balance"
)

plt.xlabel("Input probability P(1)")
plt.ylabel("Observed proportion of bit 1")
plt.title("Bit Distribution Before and After Von Neumann")
plt.ylim(0, 1.05)
plt.grid(alpha=0.25)
plt.legend()

save_plot("01_bit_distribution.png")


# FIGURE 2: SHANNON ENTROPY

plt.figure()

plt.plot(
    p,
    [to_float(r["raw_entropy"]) for r in vn],
    "o-",
    label="Raw entropy"
)

plt.plot(
    p,
    [to_float(r["processed_entropy"]) for r in vn],
    "s-",
    label="Processed entropy"
)

plt.axhline(
    1,
    linestyle="--",
    color="gray",
    label="Maximum single-bit entropy"
)

plt.xlabel("Input probability P(1)")
plt.ylabel("Shannon entropy (bits per bit)")
plt.title("Shannon Entropy Comparison")
plt.ylim(0, 1.05)
plt.grid(alpha=0.25)
plt.legend()

save_plot("02_shannon_entropy.png")


# FIGURE 3: MIN-ENTROPY

plt.figure()

plt.plot(
    p,
    [to_float(r["raw_min_entropy"]) for r in vn],
    "o-",
    label="Raw bitstream"
)

plt.plot(
    p,
    [
        to_float(r["processed_min_entropy"])
        for r in vn
    ],
    "s-",
    label="Processed bitstream"
)

plt.xlabel("Input probability P(1)")
plt.ylabel("Estimated marginal min-entropy")
plt.title("Min-Entropy Comparison")
plt.ylim(0, 1.05)
plt.grid(alpha=0.25)
plt.legend()

save_plot("03_min_entropy.png")


# FIGURE 4: RETENTION EFFICIENCY

plt.figure()

plt.plot(
    p,
    [
        to_float(r["retention_percent"])
        for r in vn
    ],
    "o-",
    label="Experimental"
)

plt.plot(
    p,
    [
        to_float(r["expected_retention_percent"])
        for r in vn
    ],
    "s--",
    label="Theoretical"
)

plt.xlabel("Input probability P(1)")
plt.ylabel("Bit retention (%)")
plt.title("Von Neumann Extraction Efficiency")
plt.grid(alpha=0.25)
plt.legend()

save_plot("04_retention_efficiency.png")


# BENCHMARK FIGURE FUNCTION

def plot_benchmark(
    metric,
    ylabel,
    title,
    filename,
    scale=1,
    log_y=False
):

    plt.figure()

    for probability in [0.5, 0.7, 0.9]:

        group = [
            r for r in benchmark
            if float(r["p_one"]) == probability
        ]

        group.sort(
            key=lambda r: int(r["n_bits"])
        )

        sizes = [
            int(r["n_bits"]) for r in group
        ]

        values = [
            to_float(r[metric]) / scale
            for r in group
        ]

        plt.plot(
            sizes,
            values,
            "o-",
            label=f"P(1) = {probability}"
        )

    plt.xscale("log")

    if log_y:
        plt.yscale("log")

    plt.xlabel("Number of input bits")
    plt.ylabel(ylabel)
    plt.title(title)

    plt.grid(
        True,
        which="both",
        alpha=0.25
    )

    plt.legend()

    save_plot(filename)


# FIGURE 5: GENERATION TIME

plot_benchmark(
    "generation_ms",
    "Generation time (ms)",
    "Bit Generation Performance",
    "05_generation_time.png",
    log_y=True
)


# FIGURE 6: EXTRACTION TIME

plot_benchmark(
    "extraction_ms",
    "Extraction time (ms)",
    "Von Neumann Processing Time",
    "06_extraction_time.png",
    log_y=True
)


# FIGURE 7: TOTAL PIPELINE TIME

plot_benchmark(
    "total_ms",
    "Total time (ms)",
    "QRNG Simulation Pipeline Performance",
    "07_pipeline_time.png",
    log_y=True
)


# FIGURE 8: THROUGHPUT

plot_benchmark(
    "throughput_bps",
    "Throughput (Mbit/s)",
    "Raw Bit Generation Throughput",
    "08_throughput.png",
    scale=1_000_000
)


# FIGURE 9: AES SUCCESS RATE

plt.figure()

for probability in [0.5, 0.7, 0.9]:

    group = [
        r for r in benchmark
        if float(r["p_one"]) == probability
    ]

    group.sort(
        key=lambda r: int(r["n_bits"])
    )

    sizes = [
        int(r["n_bits"]) for r in group
    ]

    rates = [
        int(r["aes_success_count"]) /
        int(r["repeat"]) * 100
        for r in group
    ]

    plt.plot(
        sizes,
        rates,
        "o-",
        label=f"P(1) = {probability}"
    )

plt.xscale("log")
plt.xlabel("Number of input bits")
plt.ylabel("AES completion rate (%)")
plt.title("AES-256 Pipeline Completion Rate")
plt.ylim(-5, 105)
plt.grid(alpha=0.25)
plt.legend()

save_plot("09_aes_success_rate.png")


# FIGURE 10: CORRELATION

plt.figure()

plt.plot(
    p,
    [to_float(r["raw_correlation"]) for r in vn],
    "o-",
    label="Raw bitstream"
)

plt.plot(
    p,
    [
        to_float(r["processed_correlation"])
        for r in vn
    ],
    "s-",
    label="Processed bitstream"
)

plt.axhline(
    0,
    color="gray",
    linestyle="--"
)

plt.xlabel("Input probability P(1)")
plt.ylabel("Adjacent Pearson correlation")
plt.title("Adjacent Bit Correlation")
plt.grid(alpha=0.25)
plt.legend()

save_plot("10_adjacent_correlation.png")


print("=" * 60)
print("ALL FIGURES GENERATED SUCCESSFULLY")
print("Output directory:", OUTPUT)