from flask import Blueprint, render_template

bp = Blueprint('views', __name__, template_folder="templates")


@bp.route("/")
def home():
    return render_template("home.html")

@bp.route("/my-schedule")
def my_schedule():
    return render_template("my_schedule.html")

@bp.route("/settings")
def settings():
    return render_template("settings.html")
