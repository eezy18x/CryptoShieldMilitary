from flask import Blueprint, render_template, session, redirect, send_file

from models import User
from utils.logger import log_event

import os

certificate = Blueprint("certificate", __name__)


@certificate.route("/certificate")
def view_certificate():

    if "username" not in session:
        return redirect("/login")

    user = User.query.filter_by(
        username=session["username"]
    ).first()

    if not user:
        return redirect("/login")

    log_event(
        user.username,
        "Viewed Certificate"
    )

    certificate_exists = os.path.exists(
        user.certificate_path
    )

    return render_template(
        "certificate.html",
        user=user,
        certificate_exists=certificate_exists
    )


@certificate.route("/download_certificate")
def download_certificate():

    if "username" not in session:
        return redirect("/login")

    user = User.query.filter_by(
        username=session["username"]
    ).first()

    if not user:
        return redirect("/login")

    if not os.path.exists(user.certificate_path):
        return "Certificate not found."

    log_event(
        user.username,
        "Downloaded Certificate"
    )

    return send_file(
        user.certificate_path,
        as_attachment=True
    )