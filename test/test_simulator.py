import unittest
import numpy as np

from src.quantum_simulator import simulate_measurements


class TestQuantumSimulator(unittest.TestCase):

    # Test 1: Kiem tra sinh 1000 bits
    def test_generate_bits(self):
        bits = simulate_measurements(
            n_bits=1000,
            seed=42
        )

        self.assertEqual(len(bits), 1000)
        self.assertTrue(
            set(np.unique(bits)).issubset({0, 1})
        )

        print("\nNumber of bits:", len(bits))
        print("First 20 bits:", bits[:20])

    # Test 2: Kiem tra do tai lap
    def test_reproducibility(self):
        bits_a = simulate_measurements(
            n_bits=100,
            seed=123
        )

        bits_b = simulate_measurements(
            n_bits=100,
            seed=123
        )

        self.assertTrue(
            np.array_equal(bits_a, bits_b)
        )

    # Test 3: Kiem tra nguon can bang
    def test_balanced_source(self):
        bits = simulate_measurements(
            n_bits=100_000,
            p_one=0.5,
            seed=42
        )

        ratio_one = np.mean(bits)

        print("\nBalanced ratio:", ratio_one)

        self.assertLess(
            abs(ratio_one - 0.5), 0.01
        )

    # Test 4: Kiem tra nguon thien lech
    def test_biased_source(self):
        bits = simulate_measurements(
            n_bits=100_000,
            p_one=0.7,
            seed=42
        )

        ratio_one = np.mean(bits)

        print("\nBiased ratio:", ratio_one)

        self.assertLess(
            abs(ratio_one - 0.7), 0.01
        )


if __name__ == "__main__":
    unittest.main()