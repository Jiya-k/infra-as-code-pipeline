from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.extensions import db
from app.models.category import Category
from app.models.product import Product
from app.models.user import User
from app.schemas.product_schema import CategorySchema, ProductSchema
from app.services.catalog_service import create_category, create_product, delete_product, get_product_by_id, list_categories, list_products, update_product

products_bp = Blueprint("products", __name__, url_prefix="/api/v1")
category_schema = CategorySchema()
product_schema = ProductSchema()


@products_bp.route("/categories", methods=["GET"])
def get_categories():
    categories = list_categories()
    return jsonify({"categories": [category.to_dict() for category in categories]}), 200


@products_bp.route("/categories", methods=["POST"])
@jwt_required()
def create_category_route():
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    if user.role != "admin":
        return jsonify({"error": {"message": "Forbidden."}}), 403
    data = request.get_json(silent=True) or {}
    errors = category_schema.validate(data)
    if errors:
        return jsonify({"error": {"message": "Validation failed.", "details": errors}}), 400
    category = create_category(data)
    return jsonify({"category": category.to_dict()}), 201


@products_bp.route("/products", methods=["GET"])
def get_products():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 12, type=int)
    query = request.args.get("q")
    category_id = request.args.get("category_id", type=int)
    min_price = request.args.get("min_price", type=float)
    max_price = request.args.get("max_price", type=float)
    products = list_products(query=query, category_id=category_id, min_price=min_price, max_price=max_price, page=page, per_page=per_page)
    return jsonify({
        "items": [product.to_dict() for product in products.items],
        "page": products.page,
        "pages": products.pages,
        "total": products.total,
    }), 200


@products_bp.route("/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    product = get_product_by_id(product_id)
    if not product:
        return jsonify({"error": {"message": "Product not found."}}), 404
    return jsonify({"product": product.to_dict()}), 200


@products_bp.route("/admin/products", methods=["POST"])
@jwt_required()
def create_product_route():
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    if user.role != "admin":
        return jsonify({"error": {"message": "Forbidden."}}), 403
    data = request.get_json(silent=True) or {}
    errors = product_schema.validate(data)
    if errors:
        return jsonify({"error": {"message": "Validation failed.", "details": errors}}), 400
    product = create_product(data)
    return jsonify({"product": product.to_dict()}), 201


@products_bp.route("/admin/products/<int:product_id>", methods=["PUT"])
@jwt_required()
def update_product_route(product_id):
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    if user.role != "admin":
        return jsonify({"error": {"message": "Forbidden."}}), 403
    product = Product.query.get_or_404(product_id)
    data = request.get_json(silent=True) or {}
    errors = product_schema.validate(data, partial=True)
    if errors:
        return jsonify({"error": {"message": "Validation failed.", "details": errors}}), 400
    product = update_product(product, data)
    return jsonify({"product": product.to_dict()}), 200


@products_bp.route("/admin/products/<int:product_id>", methods=["DELETE"])
@jwt_required()
def delete_product_route(product_id):
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    if user.role != "admin":
        return jsonify({"error": {"message": "Forbidden."}}), 403
    product = Product.query.get_or_404(product_id)
    delete_product(product)
    return jsonify({"message": "Product deactivated."}), 200
