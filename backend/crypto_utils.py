from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
import os

class AES256:
    def __init__(self, key=None):
        self.key = key or os.urandom(32)

    def encrypt(self, data):
        iv = os.urandom(16)

        padder = padding.PKCS7(128).padder()
        padded = padder.update(data) + padder.finalize()

        cipher = Cipher(algorithms.AES(self.key), modes.CFB(iv))
        encryptor = cipher.encryptor()

        return iv + encryptor.update(padded) + encryptor.finalize()

    def decrypt(self, encrypted):
        iv = encrypted[:16]
        cipher = Cipher(algorithms.AES(self.key), modes.CFB(iv))
        decryptor = cipher.decryptor()

        padded = decryptor.update(encrypted[16:]) + decryptor.finalize()

        unpadder = padding.PKCS7(128).unpadder()
        return unpadder.update(padded) + unpadder.finalize()
