import random
from sqlalchemy import func
from flask import render_template, request, redirect, url_for, flash
from app.blueprints.admin import admin_bp
from app.models.user import User
from app.models.device import Device
from app.models.devicelog import DeviceLog
from app.extensions import db
from flask_login import login_required, current_user

# User 001 - XpY-YdAK3@n


# Random Password Generator
def pass_gen():
    # 1. Full A-Z
    upper_case_letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    # 2. Full a-z
    lower_case_letters = "abcdefghijklmnopqrstuvwxyz"
    # 3. 0 - 9
    digits = "0123456789"
    # 4. Common allowed special characters
    special_characters = r"""!"#$%&'()*+,-./:;<=>?@[\]^_`{|}~"""

    chars = [upper_case_letters, lower_case_letters, digits, special_characters]
    password = ""

    for i in range(0, 11):
        charIndex = random.randint(0, len(chars) - 1)
        print()
        letterIndex = random.randint(0, len(chars[charIndex]) - 1)
        letter = chars[charIndex][letterIndex]
        password += letter

    return password


# Simple decorator-style check: Is the user admin?
def admin_required(func):
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash("Access denied: Admins only.", "danger")
            return redirect(url_for("index"))
        return func(*args, **kwargs)

    wrapper.__name__ = func.__name__
    return wrapper


@admin_bp.route("/dashboard")
@login_required
@admin_required
def dashboard():
    # 1. Summary Stats
    total_assets = Device.query.count()
    in_use = Device.query.filter_by(status="Deployed").count()
    maintenance = Device.query.filter_by(status="Maintenance").count()
    available = Device.query.filter_by(status="Available").count()

    page = request.args.get("page", 1, type=int)
    per_page = 10

    pagination = db.paginate(
        db.select(DeviceLog).order_by(DeviceLog.timestamp.desc()),
        page=page,
        per_page=per_page,
        error_out=False,
    )

    print("\n")
    print("\n")
    print(f"{'*' * 10}")
    print(f"{'*' * 10}")
    print(pagination)
    print(pagination.items)
    print(f"{'*' * 10}")
    print(f"{'*' * 10}")
    print("\n")
    print("\n")

    recent_logs = DeviceLog.query.all()

    category_counts = (
        db.session.query(Device.category, func.count(Device.id))
        .group_by(Device.category)
        .all()
    )

    return render_template(
        "admin/dashboard.html",
        total=total_assets,
        in_use=in_use,
        maintenance=maintenance,
        available=available,
        logs=pagination.items,
        categories=category_counts,
        pagination=pagination,
    )


@admin_bp.route("/users")
@login_required
@admin_required
def list_users():
    users = User.query.all()
    print(users)
    return render_template("admin/users.html", users=users)


@admin_bp.route("/users/add", methods=["POST"])
@login_required
@admin_required
def add_user():
    email = request.form.get("email").lower().strip()
    full_name = request.form.get("full_name")
    is_admin = True if request.form.get("is_admin") else False

    if User.query.filter_by(email=email).first():
        flash("User already exists", "warning")
    else:
        new_user = User(
            email=email, full_name=full_name, is_admin=is_admin, is_active=True
        )
        password = pass_gen()
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        flash(
            f"User {email} provisioned successfully! Here's the password {password}",
            "success",
        )

    return redirect(url_for("admin.list_users"))
