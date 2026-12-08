import math
import unittest
import numpy as np

from src.quantum_simulator import simulate_measurements
from src.postprocessing import von_neumann_extract


# Frequency Monobit Test
def frequency_test(bits):
    n = len(bits)
    s = np.sum(2 * bits.astype(int) - 1)

    return math.erfc(
        abs(s) / math.sqrt(2 * n)
    )


# Runs Test
def runs_test(bits):
    n = len(bits)
    pi = float(np.mean(bits))

    if not 0 < pi < 1:
        return None

    if abs(pi - 0.5) >= 2 / math.sqrt(n):
        return None

    v = 1 + np.count_nonzero(
        bits[1:] != bits[:-1]
    )

    numerator = abs(
        v - 2 * n * pi * (1 - pi)
    )

    denominator = (
        2 * math.sqrt(2 * n) * pi * (1 - pi)
    )

    return math.erfc(numerator / denominator)


class TestRandomness(unittest.TestCase):

    # TC01: Nguon can bang
    def test_balanced_source(self):
        bits = simulate_measurements(
            100_000, 0.5, 42
        )

        frequency = frequency_test(bits)
        runs = runs_test(bits)

        print("\nBalanced source")
        print("Frequency p-value:", frequency)
        print("Runs p-value:", runs)

        self.assertGreaterEqual(frequency, 0.01)
        self.assertIsNotNone(runs)
        self.assertGreaterEqual(runs, 0.01)

    # TC02: Nguon thien lech
    def test_biased_source(self):
        bits = simulate_measurements(
            100_000, 0.7, 42
        )

        frequency = frequency_test(bits)

        print("\nBiased source")
        print("Frequency p-value:", frequency)

        self.assertLess(frequency, 0.01)

    # TC03: Kiem tra sau Von Neumann
    def test_processed_source(self):
        raw = simulate_measurements(
            100_000, 0.7, 42
        )

        processed = von_neumann_extract(raw)

        frequency = frequency_test(processed)
        runs = runs_test(processed)

        print("\nProcessed source")
        print("Raw bits:", len(raw))
        print("Processed bits:", len(processed))
        print("Frequency p-value:", frequency)
        print("Runs p-value:", runs)

        self.assertGreaterEqual(frequency, 0.01)
        self.assertIsNotNone(runs)
        self.assertGreaterEqual(runs, 0.01)

    # TC04: Chuoi lap 010101...
    def test_alternating_source(self):
        bits = np.tile([0, 1], 50_000)

        frequency = frequency_test(bits)
        runs = runs_test(bits)

        print("\nAlternating source")
        print("Frequency p-value:", frequency)
        print("Runs p-value:", runs)

        self.assertGreaterEqual(frequency, 0.01)
        self.assertIsNotNone(runs)
        self.assertLess(runs, 0.01)

    # TC05: Nguon chi chua bit 0
    def test_constant_source(self):
        bits = np.zeros(
            100_000, dtype=np.uint8
        )

        frequency = frequency_test(bits)
        runs = runs_test(bits)

        print("\nConstant source")
        print("Frequency p-value:", frequency)
        print("Runs p-value:", runs)

        self.assertLess(frequency, 0.01)
        self.assertIsNone(runs)


if __name__ == "__main__":
    unittest.main()