from flask import Flask, render_template, session, redirect

from config import Config

from models import db, User, Document

from routes.auth import auth, bcrypt
from routes.upload import upload
from routes.inbox import inbox
from routes.logs import logs
from routes.certificate import certificate

app = Flask(__name__)

app.secret_key = "cryptoshieldmilitary2026"

app.config.from_object(Config)

db.init_app(app)

bcrypt.init_app(app)

with app.app_context():
    db.create_all()

# Register Blueprints
app.register_blueprint(auth)
app.register_blueprint(upload)
app.register_blueprint(inbox)
app.register_blueprint(logs)
app.register_blueprint(certificate)


@app.route("/")
def home():

    return render_template("index.html")


@app.route("/dashboard")
def dashboard():

    if "username" not in session:
        return redirect("/login")

    user = User.query.filter_by(
        username=session["username"]
    ).first()

    if not user:
        session.clear()
        return redirect("/login")

    uploaded_count = Document.query.filter_by(
        sender_id=user.id
    ).count()

    received_count = Document.query.filter_by(
        recipient_id=user.id
    ).count()

    verified_count = Document.query.filter_by(
        recipient_id=user.id,
        status="Verified"
    ).count()

    pending_count = Document.query.filter(
        Document.recipient_id == user.id,
        Document.status != "Verified"
    ).count()

    return render_template(
        "dashboard.html",
        user=user,
        uploaded_count=uploaded_count,
        received_count=received_count,
        verified_count=verified_count,
        pending_count=pending_count
    )


if __name__ == "__main__":
    app.run(debug=True)