from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.models.order import Order
from app.models.user import User
from app.services.order_service import get_all_orders, get_order_details, get_user_orders, update_order_status

orders_bp = Blueprint("orders", __name__, url_prefix="/api/v1")


@orders_bp.route("/orders", methods=["GET"])
@jwt_required()
def list_orders():
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    if user.role == "admin":
        orders = get_all_orders()
    else:
        orders = get_user_orders(user.id)
    return jsonify({"orders": [order.to_dict() for order in orders]}), 200


@orders_bp.route("/orders/<int:order_id>", methods=["GET"])
@jwt_required()
def get_order(order_id):
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    order = get_order_details(order_id, None if user.role == "admin" else user.id)
    if not order:
        return jsonify({"error": {"message": "Order not found."}}), 404
    return jsonify({"order": order.to_dict()}), 200


@orders_bp.route("/orders/<int:order_id>/status", methods=["PATCH"])
@jwt_required()
def update_order_status_route(order_id):
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    if user.role != "admin":
        return jsonify({"error": {"message": "Forbidden."}}), 403
    order = Order.query.get_or_404(order_id)
    payload = request.get_json(silent=True) or {}
    new_status = payload.get("status")
    note = payload.get("note")
    if not new_status:
        return jsonify({"error": {"message": "status is required."}}), 400
    try:
        order = update_order_status(order, new_status, note)
        return jsonify({"message": "Order status updated.", "order": order.to_dict()}), 200
    except ValueError as exc:
        return jsonify({"error": {"message": str(exc)}}), 400
