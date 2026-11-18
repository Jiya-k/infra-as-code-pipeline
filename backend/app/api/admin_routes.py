from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.extensions import db
from app.models.order import Order
from app.models.product import Product
from app.models.user import User

admin_bp = Blueprint("admin", __name__, url_prefix="/api/v1/admin")


def admin_required():
    user_id = int(get_jwt_identity())
    user = db.session.get(User, user_id)
    if not user or user.role != "admin":
        return None
    return user


@admin_bp.route("/dashboard", methods=["GET"])
@jwt_required()
def dashboard():
    user = admin_required()
    if user is None:
        return jsonify({"error": {"message": "Forbidden."}}), 403
    product_count = Product.query.count()
    order_count = Order.query.count()
    customer_count = User.query.filter_by(role="customer").count()
    return jsonify({
        "stats": {
            "products": product_count,
            "orders": order_count,
            "customers": customer_count,
            "admins": User.query.filter_by(role="admin").count(),
        }
    }), 200


@admin_bp.route("/users", methods=["GET"])
@jwt_required()
def users():
    user = admin_required()
    if user is None:
        return jsonify({"error": {"message": "Forbidden."}}), 403
    return jsonify({"users": [u.to_dict() for u in User.query.order_by(User.created_at.desc()).all()]}), 200
