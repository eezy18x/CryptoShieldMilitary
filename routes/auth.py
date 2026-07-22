from crypto.verification import validate_certificate
from crypto.rsa_manager import generate_keypair
from crypto.certificate_manager import issue_certificate

from flask import Blueprint, render_template, request, session, redirect
from flask_bcrypt import Bcrypt

from utils.logger import log_event
from models import db, User

bcrypt = Bcrypt()

auth = Blueprint("auth", __name__)


@auth.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        full_name = request.form["full_name"]
        military_id = request.form["military_id"]
        rank = request.form["rank"]

        username = request.form["username"]
        password = request.form["password"]

        hashed_password = bcrypt.generate_password_hash(
            password
        ).decode("utf-8")

        private_key_path, public_key_path = generate_keypair(
            username
        )

        certificate_path = issue_certificate(
            username,
            military_id,
            rank
        )

        new_user = User(
            full_name=full_name,
            military_id=military_id,
            rank=rank,
            username=username,
            password=hashed_password,
            private_key_path=private_key_path,
            public_key_path=public_key_path,
            certificate_path=certificate_path,
        )

        db.session.add(new_user)
        db.session.commit()

        log_event(
            username,
            "User Registered"
        )

        return redirect("/login?registered=1")

    return render_template("register.html")


@auth.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        user = User.query.filter_by(
            username=username
        ).first()

        if user:

            if bcrypt.check_password_hash(
                user.password,
                password
            ):

                certificate_ok = validate_certificate(
                    user.certificate_path
                )

                if not certificate_ok:

                    return render_template(
                        "login.html",
                        error="Certificate is invalid or expired."
                    )

                session["username"] = user.username

                log_event(
                    user.username,
                    "User Logged In"
                )

                return redirect("/dashboard")

        return render_template(
            "login.html",
            error="Invalid username or password."
        )

    return render_template("login.html")


@auth.route("/logout")
def logout():

    username = session.get("username")

    if username:

        log_event(
            username,
            "User Logged Out"
        )

    session.clear()

    return redirect("/")