from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes


def decrypt_aes_key(encrypted_key, private_key_path):

    with open(private_key_path, "rb") as f:

        private_key = serialization.load_pem_private_key(
            f.read(),
            password=None
        )

    aes_key = private_key.decrypt(

        encrypted_key,

        padding.OAEP(

            mgf=padding.MGF1(
                algorithm=hashes.SHA256()
            ),

            algorithm=hashes.SHA256(),

            label=None

        )

    )

    return aes_key