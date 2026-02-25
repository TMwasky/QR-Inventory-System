import os
import segno
import io
import base64
from flask import render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from app.blueprints.devices import devices_bp
from app.models.device import Device
from app.models.devicelog import DeviceLog
from app.extensions import db


@devices_bp.route("/")
@login_required
def list_devices():
    devices = Device.query.all()
    return render_template("devices/list.html", devices=devices)


@devices_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_device():
    if request.method == "POST":
        name = request.form.get("name")
        category = request.form.get("category")
        serial = request.form.get("serial_number")

        new_device = Device(name=name, category=category, serial_number=serial)
        db.session.add(new_device)
        db.session.commit()

        log = DeviceLog(
            device_id=new_device.id, user_id=current_user.id, action="Created"
        )
        db.session.add(log)
        db.session.commit()

        flash(f"Device {name} added successfully!", "success")
        return redirect(url_for("devices.list_devices"))

    return render_template("devices/form.html")


@devices_bp.route("/scan/<uuid>")
@login_required
def view_device(uuid):
    device = Device.query.filter_by(uuid=uuid).first_or_404()
    # Generate QR Code pointing to this specific URL

    qr_url = url_for("devices.view_device", uuid=uuid, _external=True)
    qrcode = segno.make(qr_url)

    # Buffer the image to a string
    out = io.BytesIO()
    qrcode.save(out, kind="png", scale=10)
    qr_base64 = base64.b64encode(out.getvalue()).decode("utf-8")

    return render_template("devices/detail.html", device=device, qr_img=qr_base64)


@devices_bp.route("/scan/<uuid>/update", methods=["POST"])
@login_required
def update_status(uuid):
    device = Device.query.filter_by(uuid=uuid).first_or_404()
    new_status = request.form.get("status")
    device.status = new_status

    log = DeviceLog(
        device_id=device.id,
        user_id=current_user.id,
        action=f"Status changed to {new_status}",
    )

    db.session.add(log)
    db.session.commit()

    flash(f"Asset {device.name} updated to {new_status}.", "success")

    return redirect(url_for("devices.view_device", uuid=uuid))
