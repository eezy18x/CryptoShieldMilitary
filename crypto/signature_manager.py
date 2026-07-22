from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import serialization


def sign_file(filepath, private_key_path):

    with open(private_key_path, "rb") as f:

        private_key = serialization.load_pem_private_key(
            f.read(),
            password=None
        )

    with open(filepath, "rb") as f:
        data = f.read()

    signature = private_key.sign(
        data,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )

    signature_path = filepath + ".sig"

    with open(signature_path, "wb") as f:
        f.write(signature)

    return signature_path