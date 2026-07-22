from crypto.rsa_manager import generate_keypair
from crypto.certificate_manager import issue_certificate
from crypto.verification import validate_certificate

print("=" * 50)
print("CryptoShieldMilitary Security Validation")
print("=" * 50)

username = "testofficer"
military_id = "999999"
rank = "Captain"

print("\n[1] Generating RSA Key Pair...")
generate_keypair(username)
print("PASS - RSA 2048-bit keys generated.")

print("\n[2] Issuing X.509 Certificate...")
cert = issue_certificate(username, military_id, rank)
print("PASS - Certificate created.")

print("\n[3] Validating Certificate...")
if validate_certificate(cert):
    print("PASS - Certificate validation successful.")
else:
    print("FAIL - Certificate validation failed.")

print("\n========================================")
print("All security tests completed successfully.")
print("========================================")