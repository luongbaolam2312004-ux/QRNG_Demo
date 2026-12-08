import unittest
import numpy as np

from cryptography.exceptions import InvalidTag

from src.quantum_simulator import simulate_measurements
from src.postprocessing import von_neumann_extract
from src.key_generator import (
    generate_demo_key,
    generate_reference_key
)
from src.crypto_demo import encrypt_message, decrypt_message


class TestAES256(unittest.TestCase):

    def setUp(self):
        self.raw = simulate_measurements(
            100_000, 0.7, 42
        )

        self.processed = von_neumann_extract(
            self.raw
        )

        self.key = generate_demo_key(
            self.processed, 256
        )

        self.message = "QRNG AES-256 Testing"

    # TC01: Kiem tra kich thuoc khoa
    def test_key_length(self):
        self.assertEqual(len(self.key), 32)

        print("\nKey length:", len(self.key), "bytes")

    # TC02: Ma hoa va giai ma
    def test_aes256_roundtrip(self):

        nonce, ciphertext = encrypt_message(
            self.key, self.message
        )

        decrypted = decrypt_message(
            self.key, nonce, ciphertext
        )

        self.assertEqual(decrypted, self.message)

        print("\nOriginal:", self.message)
        print("Decrypted:", decrypted)

    # TC03: Su dung sai khoa
    def test_wrong_key(self):

        nonce, ciphertext = encrypt_message(
            self.key, self.message
        )

        wrong_key = bytes(
            [self.key[0] ^ 1]
        ) + self.key[1:]

        with self.assertRaises(InvalidTag):
            decrypt_message(
                wrong_key, nonce, ciphertext
            )

    # TC04: Ciphertext bi thay doi
    def test_tampered_ciphertext(self):

        nonce, ciphertext = encrypt_message(
            self.key, self.message
        )

        tampered = bytearray(ciphertext)
        tampered[0] ^= 1

        with self.assertRaises(InvalidTag):
            decrypt_message(
                self.key,
                nonce,
                bytes(tampered)
            )

    # TC05: Nonce khong dung
    def test_wrong_nonce(self):

        nonce, ciphertext = encrypt_message(
            self.key, self.message
        )

        wrong_nonce = bytearray(nonce)
        wrong_nonce[0] ^= 1

        with self.assertRaises(InvalidTag):
            decrypt_message(
                self.key,
                bytes(wrong_nonce),
                ciphertext
            )

    # TC06: Khong du 256 bit
    def test_insufficient_bits(self):

        short_bits = np.zeros(
            255, dtype=np.uint8
        )

        with self.assertRaises(ValueError):
            generate_demo_key(short_bits, 256)

    # TC07: Nguon toan bit 0
    def test_constant_source(self):

        raw = simulate_measurements(
            100_000, 0.0, 42
        )

        processed = von_neumann_extract(raw)

        self.assertEqual(len(processed), 0)

        with self.assertRaises(ValueError):
            generate_demo_key(processed, 256)

    # TC08: Khoa tham chieu CSPRNG
    def test_reference_key(self):

        key = generate_reference_key(256)

        self.assertEqual(len(key), 32)

        nonce, ciphertext = encrypt_message(
            key, self.message
        )

        decrypted = decrypt_message(
            key, nonce, ciphertext
        )

        self.assertEqual(decrypted, self.message)

    # TC09: Cung seed sinh lai cung khoa
    def test_same_seed_reproducibility(self):

        raw2 = simulate_measurements(
            100_000, 0.7, 42
        )

        processed2 = von_neumann_extract(raw2)

        key2 = generate_demo_key(
            processed2, 256
        )

        self.assertEqual(self.key, key2)

        print("\nSame seed produces same demo key")

    # TC10: Kiem tra kich thuoc khoa khong hop le
    def test_invalid_key_size(self):

        with self.assertRaises(ValueError):
            generate_demo_key(
                self.processed, 255
            )


if __name__ == "__main__":
    unittest.main()