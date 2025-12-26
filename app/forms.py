from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Length, Regexp, EqualTo, ValidationError
from models import SSession
from models.user import User


def username_exists(form, field):
    username = field.data
    with SSession() as session:
        if session.query(User).filter_by(username=username).first():
            raise ValidationError("Username is already registered")


class RegisterForm(FlaskForm):
    username = StringField("Username", validators=[
        DataRequired(),
        Length(min=3, max=30),
        Regexp(r"^[a-zA-Z0-9_-]+$",
               message="Only letters, digits, underscores and dashes are allowed"),
        username_exists
    ])
    password = PasswordField("Password", validators=[
        DataRequired(),
        Length(min=8, max=50, message="Password must be 8-50 characters")
    ])
    confirm_password = PasswordField("Confirm Password", validators=[
        DataRequired(),
        EqualTo("password", message="Passwords must match")
    ])
    submit = SubmitField("Create account")


class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Log in")
