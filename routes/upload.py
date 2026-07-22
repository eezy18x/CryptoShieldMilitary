from flask import Blueprint, render_template, request, session, redirect
from models import User, Document, db

import os

from crypto.aes_manager import encrypt_file
from crypto.rsa_encrypt import encrypt_aes_key
from crypto.signature import sign_file
from crypto.hash_manager import calculate_hash

from utils.logger import log_event

upload = Blueprint("upload", __name__)


@upload.route("/upload", methods=["GET", "POST"])
def upload_file():

    # User must be logged in
    if "username" not in session:
        return redirect("/login")

    # Current logged in user
    sender = User.query.filter_by(
        username=session["username"]
    ).first()

    # All other users are possible recipients
    recipients = User.query.filter(
        User.username != session["username"]
    ).all()

    if request.method == "POST":

        uploaded_file = request.files["file"]

        if uploaded_file.filename == "":
            return "No file selected."

        recipient_id = int(request.form["recipient"])

        classification = request.form["classification"]

        recipient = User.query.get(recipient_id)

        # Create folders if they don't exist
        os.makedirs("uploads", exist_ok=True)
        os.makedirs("signatures", exist_ok=True)

        # -----------------------------
        # Save original uploaded file
        # -----------------------------

        original_path = os.path.join(
            "uploads",
            uploaded_file.filename
        )

        uploaded_file.save(original_path)

        # -----------------------------
        # AES Encrypt File
        # -----------------------------

        encrypted_path, aes_key = encrypt_file(
            original_path
        )

        # -----------------------------
        # Encrypt AES Key using
        # recipient public key
        # -----------------------------

        encrypted_key = encrypt_aes_key(
            aes_key,
            recipient.public_key_path
        )

        # -----------------------------
        # Digital Signature
        # -----------------------------

        signature = sign_file(
            encrypted_path,
            sender.private_key_path
        )

        signature_filename = uploaded_file.filename + ".sig"

        signature_path = os.path.join(
            "signatures",
            signature_filename
        )

        with open(signature_path, "wb") as sig_file:
            sig_file.write(signature)

        # -----------------------------
        # SHA256 Hash
        # -----------------------------

        file_hash = calculate_hash(
            encrypted_path
        )

        # -----------------------------
        # Delete Original File
        # -----------------------------

        if os.path.exists(original_path):
            os.remove(original_path)

        # -----------------------------
        # Save Document Metadata
        # -----------------------------

        document = Document(

            original_filename=uploaded_file.filename,

            encrypted_filename=encrypted_path,

            sender_id=sender.id,

            recipient_id=recipient.id,

            classification=classification,

            encrypted_key=encrypted_key,

            signature_path=signature_path,

            file_hash=file_hash,

            status="Encrypted"

        )

        db.session.add(document)
        db.session.commit()

        # -----------------------------
        # Audit Log
        # -----------------------------

        log_event(
            sender.username,
            f"Uploaded encrypted document '{uploaded_file.filename}' for {recipient.username}"
        )

        return redirect("/inbox")

    return render_template(
        "upload.html",
        user=sender,
        recipients=recipients
    )