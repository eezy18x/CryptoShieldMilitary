from flask import Blueprint, render_template, session, redirect

from models import AuditLog

logs = Blueprint("logs", __name__)


@logs.route("/logs")
def audit_logs():

    if "username" not in session:
        return redirect("/login")

    logs_data = AuditLog.query.order_by(
        AuditLog.timestamp.desc()
    ).all()

    return render_template(
        "logs.html",
        logs=logs_data
    )