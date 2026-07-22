import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def encrypt_file(filepath):

    key = AESGCM.generate_key(bit_length=256)

    aes = AESGCM(key)

    nonce = os.urandom(12)

    with open(filepath, "rb") as f:
        data = f.read()

    encrypted = aes.encrypt(
        nonce,
        data,
        None
    )

    encrypted_path = filepath + ".enc"

    with open(encrypted_path, "wb") as f:
        f.write(nonce + encrypted)

    return encrypted_path, key