import os
import datetime

from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization


def issue_certificate(username, military_id, rank):

    # Load CA Private Key
    with open("storage/ca/ca_private.pem", "rb") as f:
        ca_private_key = serialization.load_pem_private_key(
            f.read(),
            password=None
        )

    # Load CA Certificate
    with open("storage/ca/ca_certificate.pem", "rb") as f:
        ca_certificate = x509.load_pem_x509_certificate(f.read())

    # Load User Public Key
    with open(f"storage/users/{username}/public.pem", "rb") as f:
        public_key = serialization.load_pem_public_key(f.read())

    subject = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, "NP"),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, "CryptoShieldMilitary"),
        x509.NameAttribute(NameOID.ORGANIZATIONAL_UNIT_NAME, rank),
        x509.NameAttribute(NameOID.COMMON_NAME, username),
        x509.NameAttribute(NameOID.USER_ID, military_id),
    ])

    certificate = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(ca_certificate.subject)
        .public_key(public_key)
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.datetime.utcnow())
        .not_valid_after(
            datetime.datetime.utcnow() + datetime.timedelta(days=365)
        )
        .sign(ca_private_key, hashes.SHA256())
    )

    certificate_path = f"storage/users/{username}/certificate.pem"

    with open(certificate_path, "wb") as f:
        f.write(
            certificate.public_bytes(
                serialization.Encoding.PEM
            )
        )

    return certificate_path