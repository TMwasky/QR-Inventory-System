from app import create_app, db
from app.models.user import User

app = create_app()

with app.app_context():
    # Clearing old records
    User.query.delete()
    admin = User(email="test_email@company.com", full_name="Sys Admin", is_admin=True)
    admin.set_password("admin123")

    db.session.add(admin)
    db.session.commit()
    print("Admin user provisioned. With password: admin123")
