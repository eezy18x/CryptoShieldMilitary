from flask import Blueprint, render_template, session, redirect, send_file

from models import User, Document, db

from crypto.verification import validate_certificate
from crypto.verify_signature import verify_signature
from crypto.rsa_decrypt import decrypt_aes_key
from crypto.aes_decrypt import decrypt_file

from utils.logger import log_event

from datetime import datetime

import hashlib
import os

inbox = Blueprint("inbox", __name__)


@inbox.route("/inbox")
def inbox_page():

    if "username" not in session:
        return redirect("/login")

    user = User.query.filter_by(
        username=session["username"]
    ).first()

    documents = Document.query.filter_by(
        recipient_id=user.id
    ).all()

    return render_template(
        "inbox.html",
        user=user,
        documents=documents
    )


@inbox.route("/verify/<int:document_id>")
def verify_document(document_id):

    if "username" not in session:
        return redirect("/login")

    recipient = User.query.filter_by(
        username=session["username"]
    ).first()

    document = Document.query.get_or_404(document_id)

    sender = User.query.get(document.sender_id)

    # ---------------------------------
    # Locate encrypted file
    # ---------------------------------

    encrypted_path = document.encrypted_filename

    if not os.path.exists(encrypted_path):

        encrypted_path = os.path.join(
            "encrypted",
            os.path.basename(encrypted_path)
        )

    if not os.path.exists(encrypted_path):

        encrypted_path = os.path.join(
            "uploads",
            os.path.basename(document.encrypted_filename)
        )

    if not os.path.exists(encrypted_path):
        return "Encrypted file not found."

    # ---------------------------------
    # Verify Certificate
    # ---------------------------------

    if not validate_certificate(sender.certificate_path):
        return "Certificate Verification Failed"

    # ---------------------------------
    # Verify Digital Signature
    # ---------------------------------

    verify_signature(
        encrypted_path,
        document.signature_path,
        sender.public_key_path
    )

    # ---------------------------------
    # Verify SHA256 Hash
    # ---------------------------------

    with open(encrypted_path, "rb") as f:

        current_hash = hashlib.sha256(
            f.read()
        ).hexdigest()

    if current_hash != document.file_hash:
        return "Integrity Check Failed"

    # ---------------------------------
    # Recover AES Key
    # ---------------------------------

    aes_key = decrypt_aes_key(
        document.encrypted_key,
        recipient.private_key_path
    )

    # ---------------------------------
    # Decrypt File
    # ---------------------------------

    os.makedirs("downloads", exist_ok=True)

    output_file = os.path.join(
        "downloads",
        document.original_filename
    )

    decrypt_file(
        encrypted_path,
        output_file,
        aes_key
    )

    # ---------------------------------
    # Update Status
    # ---------------------------------

    document.status = "Verified"

    db.session.commit()

    # ---------------------------------
    # Audit Log
    # ---------------------------------

    log_event(
        recipient.username,
        f"Verified document '{document.original_filename}' sent by {sender.username}"
    )

    return render_template(
        "verified.html",
        document=document,
        sender=sender,
        recipient=recipient
    )


@inbox.route("/download/<int:document_id>")
def download_file(document_id):

    if "username" not in session:
        return redirect("/login")

    document = Document.query.get_or_404(document_id)

    file_path = os.path.join(
        "downloads",
        document.original_filename
    )

    if not os.path.exists(file_path):
        return "Decrypted file not found."

    # ---------------------------------
    # Update Download Time
    # ---------------------------------

    document.download_time = datetime.utcnow()

    db.session.commit()

    # ---------------------------------
    # Audit Log
    # ---------------------------------

    log_event(
        session["username"],
        f"Downloaded document '{document.original_filename}'"
    )

    return send_file(
        file_path,
        as_attachment=True
    )