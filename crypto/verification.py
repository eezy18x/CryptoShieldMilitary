from cryptography import x509
from datetime import datetime, timezone


def validate_certificate(certificate_path):

    with open(certificate_path, "rb") as f:
        certificate = x509.load_pem_x509_certificate(f.read())

    now = datetime.now(timezone.utc)

    if now < certificate.not_valid_before_utc:
        return False

    if now > certificate.not_valid_after_utc:
        return False

    return True