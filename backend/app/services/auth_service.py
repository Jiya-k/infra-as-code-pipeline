from datetime import timedelta

from flask_jwt_extended import create_access_token
from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db
from app.models.user import User


def register_user(data):
    email = data["email"].lower().strip()
    existing = User.query.filter_by(email=email).first()
    if existing:
        raise ValueError("User already exists.")

    user = User(
        email=email,
        password_hash=generate_password_hash(data["password"]),
        first_name=data["first_name"].strip(),
        last_name=data["last_name"].strip(),
        role="customer",
    )
    db.session.add(user)
    db.session.commit()
    return user


def authenticate_user(email, password):
    user = User.query.filter_by(email=email.lower().strip()).first()
    if not user or not check_password_hash(user.password_hash, password):
        raise ValueError("Invalid email or password.")
    if not user.is_active:
        raise ValueError("User is not active.")
    token = create_access_token(identity=str(user.id), expires_delta=timedelta(hours=12))
    return user, token


def get_user_by_id(user_id):
    return User.query.get(user_id)


def update_profile(user, payload):
    if payload.get("first_name"):
        user.first_name = payload["first_name"].strip()
    if payload.get("last_name"):
        user.last_name = payload["last_name"].strip()
    db.session.commit()
    return user
