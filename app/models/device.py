import uuid
from datetime import datetime
from app.extensions import db
from sqlalchemy.sql import func


class Device(db.Model):
    __tablename__ = "devices"

    id = db.Column(db.Integer, primary_key=True)
    uuid = db.Column(
        db.String(36), unique=True, nullable=False, default=lambda: str(uuid.uuid4())
    )
    name = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(50))
    serial_number = db.Column(db.String(100), unique=True)
    status = db.Column(db.String(20), default="Available")  # Available, Deployed

    created_at = db.Column(db.DateTime, server_default=func.now())

    def __repr__(self):
        return f"<Device> {self.name} {self.category} {self.serial_number}"
