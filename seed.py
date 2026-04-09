from app import create_app, db
from app.models.user import User
import os

password = os.environ.get("ADMIN_PASSWORD", "admin123")

app = create_app()

with app.app_context():
    admin = User.query.filter_by(email="test_email@company.com").first()

    if not admin:
        admin = User(
            email="test_email@company.com", full_name="Sys Admin", is_admin=True
        )
        admin.set_password(password)

        db.session.add(admin)
        db.session.commit()

        print("Admin user provisioned.")
    else:
        print("Admin user already exists.")
