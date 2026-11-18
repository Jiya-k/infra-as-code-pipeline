from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.extensions import db
from app.models.user import User
from app.schemas.auth_schema import LoginSchema, ProfileUpdateSchema, RegisterSchema
from app.services.auth_service import authenticate_user, register_user, update_profile

auth_bp = Blueprint("auth", __name__, url_prefix="/api/v1/auth")

register_schema = RegisterSchema()
login_schema = LoginSchema()
profile_schema = ProfileUpdateSchema()


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    errors = register_schema.validate(data)
    if errors:
        return jsonify({"error": {"message": "Validation failed.", "details": errors}}), 400
    try:
        user = register_user(data)
        return jsonify({"message": "User registered successfully.", "user": user.to_dict()}), 201
    except ValueError as exc:
        return jsonify({"error": {"message": str(exc)}}), 409


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    errors = login_schema.validate(data)
    if errors:
        return jsonify({"error": {"message": "Validation failed.", "details": errors}}), 400
    try:
        user, token = authenticate_user(data["email"], data["password"])
        return jsonify({"token": token, "user": user.to_dict()}), 200
    except ValueError as exc:
        return jsonify({"error": {"message": str(exc)}}), 401


@auth_bp.route("/profile", methods=["GET"])
@jwt_required()
def profile():
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    return jsonify({"user": user.to_dict()}), 200


@auth_bp.route("/profile", methods=["PUT"])
@jwt_required()
def update_profile_route():
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    data = request.get_json(silent=True) or {}
    errors = profile_schema.validate(data)
    if errors:
        return jsonify({"error": {"message": "Validation failed.", "details": errors}}), 400
    updated = update_profile(user, data)
    return jsonify({"user": updated.to_dict()}), 200


@auth_bp.route("/logout", methods=["POST"])
@jwt_required()
def logout():
    return jsonify({"message": "Logout successful."}), 200
