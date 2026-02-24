from flask import render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, login_required, current_user
from app.blueprints.auth import auth_bp
from app.models.user import User
from app.extensions import login_manager


# Tells Flask-Login how to load a user form the ID stored in the session
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# @auth_bp.route("/login")
# def login():
#     if current_user.is_authenticated:
#         return redirect(url_for("devices.list_devices"))
#     return render_template("auth/login.html")


# @auth_bp.route("/logout")
# @login_required
# def logout():
#     logout_user()
#     return redirect(url_for("auth.login"))


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        user = User.query.filter_by(email=email).first()

        # Check if user exists, is active, and password is correct
        if user and user.is_active and user.check_password(password):
            login_user(user)
            return redirect(url_for("admin.list_users"))

        flash("Invalid email or password, or account not provisioned.", "danger")

    return render_template("auth/login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    if session.get("was_once_logged_in"):
        del session["was_once_logged_in"]
    flash("You have successfully logged yourself out.", "success")

    return redirect("/")
