from app.extensions import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash


class User(db.Model, UserMixin):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    full_name = db.Column(db.String(100))
    password_hash = db.Column(db.String(256))

    # # SSO Specific Field
    # sso_id = db.Column(db.String(200), unique=True, nullable=True)

    # Provisioning Flags
    is_active = db.Column(db.Boolean, default=True)  # Set False to revoke access
    is_admin = db.Column(db.Boolean, default=False)  # For the Admin console

    # Relationships
    logs = db.relationship("DeviceLog", backref="user", lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User> {self.email}"
