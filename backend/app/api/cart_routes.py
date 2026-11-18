from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.models.user import User
from app.services.cart_service import add_to_cart, get_cart_summary, remove_cart_item, update_cart_item

cart_bp = Blueprint("cart", __name__, url_prefix="/api/v1")


@cart_bp.route("/cart", methods=["GET"])
@jwt_required()
def get_cart():
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    summary = get_cart_summary(user.id)
    return jsonify(summary), 200


@cart_bp.route("/cart/items", methods=["POST"])
@jwt_required()
def add_item():
    user_id = int(get_jwt_identity())
    payload = request.get_json(silent=True) or {}
    product_id = payload.get("product_id")
    quantity = payload.get("quantity", 1)
    if not product_id:
        return jsonify({"error": {"message": "product_id is required."}}), 400
    try:
        get_cart_summary(user_id)
        cart = add_to_cart(user_id, int(product_id), int(quantity))
        return jsonify({"message": "Item added to cart.", "cart": {"id": cart.id}}), 201
    except ValueError as exc:
        return jsonify({"error": {"message": str(exc)}}), 400


@cart_bp.route("/cart/items/<int:item_id>", methods=["PUT"])
@jwt_required()
def update_item(item_id):
    user_id = int(get_jwt_identity())
    payload = request.get_json(silent=True) or {}
    quantity = payload.get("quantity", 1)
    try:
        cart = update_cart_item(user_id, item_id, int(quantity))
        return jsonify({"message": "Cart item updated.", "cart_id": cart.id}), 200
    except ValueError as exc:
        return jsonify({"error": {"message": str(exc)}}), 400


@cart_bp.route("/cart/items/<int:item_id>", methods=["DELETE"])
@jwt_required()
def remove_item(item_id):
    user_id = int(get_jwt_identity())
    try:
        cart = remove_cart_item(user_id, item_id)
        return jsonify({"message": "Cart item removed.", "cart_id": cart.id}), 200
    except ValueError as exc:
        return jsonify({"error": {"message": str(exc)}}), 400
