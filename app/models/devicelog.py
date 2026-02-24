from datetime import datetime, timezone
from app.extensions import db
from sqlalchemy.sql import func


class DeviceLog(db.Model):
    __tablename__ = "device_logs"

    id = db.Column(db.Integer, primary_key=True)
    device_id = db.Column(db.Integer, db.ForeignKey("devices.id"), nullable=False)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=True
    )  # Null if system generated

    action = db.Column(
        db.String(50), nullable=False
    )  # "scanned", "status change" "assigned"
    note = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, server_default=func.now())
