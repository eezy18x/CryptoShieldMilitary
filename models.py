from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class User(db.Model):

    __tablename__ = "user"

    id = db.Column(db.Integer, primary_key=True)

    full_name = db.Column(
        db.String(100),
        nullable=False
    )

    military_id = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    rank = db.Column(
        db.String(50),
        nullable=False
    )

    username = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    password = db.Column(
        db.String(255),
        nullable=False
    )

    certificate_path = db.Column(
        db.String(255),
        nullable=False
    )

    public_key_path = db.Column(
        db.String(255),
        nullable=False
    )

    private_key_path = db.Column(
        db.String(255),
        nullable=False
    )

    def __repr__(self):
        return f"<User {self.username}>"


class Document(db.Model):

    __tablename__ = "document"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    original_filename = db.Column(
        db.String(255),
        nullable=False
    )

    encrypted_filename = db.Column(
        db.String(255),
        nullable=False
    )

    sender_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    recipient_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    classification = db.Column(
        db.String(30),
        nullable=False
    )

    signature_path = db.Column(
        db.String(255),
        nullable=False
    )

    encrypted_key = db.Column(
        db.LargeBinary,
        nullable=False
    )

    file_hash = db.Column(
        db.String(255),
        nullable=False
    )

    status = db.Column(
        db.String(30),
        default="Pending",
        nullable=False
    )

    upload_time = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    download_time = db.Column(
        db.DateTime,
        nullable=True
    )

    sender = db.relationship(
        "User",
        foreign_keys=[sender_id]
    )

    recipient = db.relationship(
        "User",
        foreign_keys=[recipient_id]
    )

    def __repr__(self):
        return f"<Document {self.original_filename}>"


class AuditLog(db.Model):

    __tablename__ = "audit_log"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    username = db.Column(
        db.String(50),
        nullable=False
    )

    action = db.Column(
        db.String(255),
        nullable=False
    )

    timestamp = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    def __repr__(self):
        return f"<AuditLog {self.username}>"