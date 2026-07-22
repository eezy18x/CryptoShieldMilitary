from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def decrypt_file(encrypted_path, output_path, key):

    with open(encrypted_path, "rb") as f:

        data = f.read()

    nonce = data[:12]

    ciphertext = data[12:]

    aes = AESGCM(key)

    plaintext = aes.decrypt(
        nonce,
        ciphertext,
        None
    )

    with open(output_path, "wb") as f:

        f.write(plaintext)