from models import db, AuditLog


def log_event(username, action):

    try:

        log = AuditLog(
            username=username,
            action=action
        )

        db.session.add(log)
        db.session.commit()

    except Exception as e:

        db.session.rollback()

        print(
            f"[Audit Log Error] {e}"
        )