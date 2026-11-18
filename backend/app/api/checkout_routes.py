from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.models.user import User
from app.schemas.order_schema import CheckoutSchema
from app.services.order_service import create_order_from_cart

checkout_bp = Blueprint("checkout", __name__, url_prefix="/api/v1")
checkout_schema = CheckoutSchema()


@checkout_bp.route("/checkout", methods=["POST"])
@jwt_required()
def checkout():
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    payload = request.get_json(silent=True) or {}
    errors = checkout_schema.validate(payload)
    if errors:
        return jsonify({"error": {"message": "Validation failed.", "details": errors}}), 400
    try:
        order = create_order_from_cart(user.id, payload)
        return jsonify({"message": "Order created successfully.", "order": order.to_dict()}), 201
    except ValueError as exc:
        return jsonify({"error": {"message": str(exc)}}), 400
