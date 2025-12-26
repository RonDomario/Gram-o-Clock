from flask import Blueprint, render_template, redirect, url_for, flash, jsonify, request, session as flask_session
from flask_login import login_user, logout_user, current_user
from .extensions import login_manager
from models import SSession
from models.user import User
from .forms import RegisterForm, LoginForm
import secrets
from redis_client import redis_
import time
from os import getenv
import io
import qrcode
import base64

bp = Blueprint("auth", __name__, template_folder="templates")


def generate_passphrase(username):
    passphrase = f"{username}@{secrets.token_urlsafe(8)}"
    key = f"passphrase:{username}"
    redis_.setex(key, 120, passphrase)
    redis_.setex(f"generated_at:{username}", 120, time.time())
    return passphrase

@login_manager.user_loader
def load_user(user_id):
    with SSession() as session:
        result = session.get(User, int(user_id))
    return result


@login_manager.unauthorized_handler
def unauthorized():
    return redirect(url_for("auth.login"))


@bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("views.home"))
    form = RegisterForm()
    if form.validate_on_submit():
        with SSession() as session:
            u = User(username=form.username.data)
            u.set_password(form.password.data)
            session.add(u)
            session.commit()
            login_user(u)
            return redirect(url_for("auth.link_telegram"))
    return render_template("auth/register.html", form=form)


@bp.route("/link-telegram")
def link_telegram():
    if not current_user.is_authenticated:
        return redirect(url_for("auth.login"))
    passphrase = flask_session.get('current_passphrase')
    generated_at = flask_session.get('passphrase_generated_at', 0)
    BOT_USERNAME = getenv("BOT_USERNAME")
    if not passphrase or (time.time() - generated_at) > 120:
        passphrase = generate_passphrase(current_user.username)
        flask_session['current_passphrase'] = passphrase
        flask_session['passphrase_generated_at'] = time.time()
    telegram_link = f"https://t.me/{BOT_USERNAME}?start={passphrase}"
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(telegram_link)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")

    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    qr_code_b64 = base64.b64encode(buffer.getvalue()).decode()

    return render_template(
        "auth/link_telegram.html",
        passphrase=passphrase,
        qr_code_b64=qr_code_b64,
        telegram_deep_link=telegram_link,
        bot_username=BOT_USERNAME
    )


@bp.route("/refresh-passphrase")
def refresh_passphrase():
    if not current_user.is_authenticated:
        return jsonify({"success": False}), 401

    old_passphrase = flask_session.pop('current_passphrase', None)
    if old_passphrase:
        redis_.delete(f"telegram_link:{old_passphrase}")
        redis_.delete(f"generated_at:{old_passphrase}")

    new_passphrase = generate_passphrase(current_user.username)
    flask_session['current_passphrase'] = new_passphrase
    flask_session['passphrase_generated_at'] = time.time()

    return jsonify({"success": True, "passphrase": new_passphrase})


@bp.route("/check-link-status")
def check_link_status():
    if not current_user.is_authenticated:
        return jsonify({"linked": False}), 401

    with SSession() as session:
        user = session.get(User, current_user.id)
        return jsonify({"linked": bool(user.telegram_id)})


@bp.route("/link-later")
def link_later():
    old_passphrase = flask_session.pop('current_passphrase', None)
    if old_passphrase:
        redis_.delete(f"telegram_link:{old_passphrase}")
        redis_.delete(f"generated_at:{old_passphrase}")

    flash("You can link your Telegram account later from Settings.", "info")
    return redirect(url_for("views.home"))

@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("views.home"))
    form = LoginForm()
    if form.validate_on_submit():
        with SSession() as session:
            u = session.query(User).filter_by(username=form.username.data).first()
            if u and u.check_password(form.password.data):
                login_user(u, remember=True)
                return redirect(request.args.get("next") or url_for("views.home"))
            flash("Invalid credentials", "danger")
    return render_template("auth/login.html", form=form)


@bp.route("/logout")
def logout():
    logout_user()
    return redirect(url_for("views.home"))
