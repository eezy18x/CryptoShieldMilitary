from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
import os

KEY_FOLDER = "storage/users"

os.makedirs(KEY_FOLDER, exist_ok=True)

def generate_keypair(username):

    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )

    public_key = private_key.public_key()

    user_folder = os.path.join(KEY_FOLDER, username)

    os.makedirs(user_folder, exist_ok=True)

    private_path = os.path.join(user_folder, "private.pem")
    public_path = os.path.join(user_folder, "public.pem")

    with open(private_path, "wb") as f:
        f.write(
            private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            )
        )

    with open(public_path, "wb") as f:
        f.write(
            public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
        )

    return private_path, public_path