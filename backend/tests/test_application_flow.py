import os

import pytest
from flask import json
from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models.category import Category
from app.models.product import Product
from app.models.user import User


@pytest.fixture
def test_app():
    os.environ["ADMIN_EMAIL"] = "admin@example.com"
    os.environ["ADMIN_PASSWORD"] = "AdminPass123!"
    app = create_app("testing")
    with app.app_context():
        db.drop_all()
        db.create_all()
        user = User(
            email="customer@example.com",
            password_hash=generate_password_hash("Password123!"),
            first_name="Jane",
            last_name="Doe",
            role="customer",
        )
        admin = User(
            email="admin@example.com",
            password_hash=generate_password_hash("AdminPass123!"),
            first_name="Admin",
            last_name="User",
            role="admin",
        )
        category = Category(name="Electronics", slug="electronics", description="Electronics")
        product = Product(name="Laptop", slug="laptop", description="Gaming laptop", price=999.99, stock=5, category=category, image_url="https://example.com/laptop.png")
        db.session.add_all([user, admin, category, product])
        db.session.commit()
    with app.test_client() as client:
        yield app, client


def login(client, email, password):
    response = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.get_data(as_text=True)
    return response.get_json()["token"]


def test_user_registration_and_login(test_app):
    _, client = test_app
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "newuser@example.com",
            "password": "Password123!",
            "first_name": "Alice",
            "last_name": "Smith",
        },
    )
    assert response.status_code == 201
    token = login(client, "newuser@example.com", "Password123!")
    assert token

    profile_response = client.get(
        "/api/v1/auth/profile",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert profile_response.status_code == 200
    payload = profile_response.get_json()["user"]
    assert payload["email"] == "newuser@example.com"


def test_product_catalog_and_search(test_app):
    _, client = test_app
    token = login(client, "admin@example.com", "AdminPass123!")
    response = client.get("/api/v1/products?q=laptop")
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["items"]
    product_id = payload["items"][0]["id"]

    detail = client.get(f"/api/v1/products/{product_id}")
    assert detail.status_code == 200
    assert detail.get_json()["product"]["name"] == "Laptop"

    create_response = client.post(
        "/api/v1/admin/products",
        json={
            "name": "Keyboard",
            "description": "Mechanical keyboard",
            "price": 79.99,
            "stock": 10,
            "image_url": "https://example.com/keyboard.png",
            "category_id": 1,
            "slug": "keyboard",
            "is_active": True,
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert create_response.status_code == 201


def test_cart_and_checkout_update_inventory(test_app):
    _, client = test_app
    token = login(client, "customer@example.com", "Password123!")
    add_response = client.post(
        "/api/v1/cart/items",
        json={"product_id": 1, "quantity": 2},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert add_response.status_code == 201

    cart_response = client.get("/api/v1/cart", headers={"Authorization": f"Bearer {token}"})
    assert cart_response.status_code == 200
    payload = cart_response.get_json()
    assert payload["total"] == 1999.98

    checkout_response = client.post(
        "/api/v1/checkout",
        json={
            "shipping_name": "Jane Doe",
            "shipping_address": "456 Market St",
            "shipping_city": "New York",
            "shipping_postal_code": "10001",
            "shipping_country": "USA",
            "payment_method": "cash_on_delivery",
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert checkout_response.status_code == 201
    order_payload = checkout_response.get_json()["order"]
    assert order_payload["status"] == "pending"
    assert float(order_payload["total_amount"]) == 1999.98

    product = Product.query.get(1)
    assert product.stock == 3


def test_admin_authorization_and_order_status_update(test_app):
    _, client = test_app
    customer_token = login(client, "customer@example.com", "Password123!")
    admin_token = login(client, "admin@example.com", "AdminPass123!")

    forbidden_response = client.get(
        "/api/v1/admin/dashboard",
        headers={"Authorization": f"Bearer {customer_token}"},
    )
    assert forbidden_response.status_code == 403

    client.post(
        "/api/v1/cart/items",
        json={"product_id": 1, "quantity": 1},
        headers={"Authorization": f"Bearer {customer_token}"},
    )
    client.post(
        "/api/v1/checkout",
        json={
            "shipping_name": "Jane Doe",
            "shipping_address": "789 Example Ave",
            "shipping_city": "Boston",
            "shipping_postal_code": "02110",
            "shipping_country": "USA",
            "payment_method": "cash_on_delivery",
        },
        headers={"Authorization": f"Bearer {customer_token}"},
    )

    orders_response = client.get("/api/v1/orders", headers={"Authorization": f"Bearer {admin_token}"})
    assert orders_response.status_code == 200
    assert orders_response.get_json()["orders"]

    order = orders_response.get_json()["orders"][0]
    update_response = client.patch(
        f"/api/v1/orders/{order['id']}/status",
        json={"status": "confirmed", "note": "Accepted"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert update_response.status_code == 200
    assert update_response.get_json()["order"]["status"] == "confirmed"
