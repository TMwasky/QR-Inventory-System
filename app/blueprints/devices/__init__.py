from flask import Blueprint, render_template

devices_bp = Blueprint("devices", __name__)
from . import routes
