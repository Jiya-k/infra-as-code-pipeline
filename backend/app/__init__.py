import os

from flask import Flask
from werkzeug.exceptions import HTTPException
from werkzeug.security import generate_password_hash

from app.api.admin_routes import admin_bp
from app.api.auth_routes import auth_bp
from app.api.cart_routes import cart_bp
from app.api.checkout_routes import checkout_bp
from app.api.health_routes import health_bp
from app.api.orders_routes import orders_bp
from app.api.products_routes import products_bp
from app.config import config, get_config_name
from app.extensions import cors, db, jwt, migrate
from app.logging_config import configure_logging
from app.models.category import Category
from app.models.product import Product
from app.models.user import User


def seed_initial_data():
    """Create the initial admin and sample products when explicitly requested."""
    admin_email = os.getenv("ADMIN_EMAIL")
    admin_password = os.getenv("ADMIN_PASSWORD")

    if admin_email and admin_password:
        normalized_email = admin_email.lower().strip()
        existing = User.query.filter_by(email=normalized_email).first()

        if not existing:
            admin = User(
                email=normalized_email,
                password_hash=generate_password_hash(admin_password),
                first_name=os.getenv("ADMIN_FIRST_NAME", "System"),
                last_name=os.getenv("ADMIN_LAST_NAME", "Admin"),
                role="admin",
                is_active=True,
            )
            db.session.add(admin)

    if Product.query.count() == 0:
        category = Category.query.filter_by(slug="electronics").first()

        if not category:
            category = Category(
                name="Electronics",
                slug="electronics",
                description="Core electronics and gadgets",
            )
            db.session.add(category)
            db.session.flush()

        sample_products = [
            Product(
                name="Laptop Pro",
                slug="laptop-pro",
                description="Ultra-light laptop for work and travel",
                price=1299.99,
                stock=12,
                image_url="https://images.unsplash.com/photo-1496181133206-80ce9b88a853?auto=format&fit=crop&w=900&q=80",
                category_id=category.id,
                is_active=True,
            ),
            Product(
                name="Wireless Headphones",
                slug="wireless-headphones",
                description="Noise-cancelling over-ear audio experience",
                price=199.99,
                stock=22,
                image_url="https://images.unsplash.com/photo-1546435770-a3e426bf472b?auto=format&fit=crop&w=900&q=80",
                category_id=category.id,
                is_active=True,
            ),
            Product(
                name="Smart Watch",
                slug="smart-watch",
                description="Fitness tracking and notifications in one device",
                price=249.99,
                stock=18,
                image_url="https://images.unsplash.com/photo-1546868871-7041f2a55e12?auto=format&fit=crop&w=900&q=80",
                category_id=category.id,
                is_active=True,
            ),
        ]

        db.session.add_all(sample_products)

    db.session.commit()


def create_app(config_name=None):
    selected_name = get_config_name(config_name)
    app = Flask(__name__)

    selected_config = config.get(selected_name, config["default"])
    app.config.from_object(selected_config)
    selected_config.init_app(app)

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    cors.init_app(
        app,
        resources={
            r"/api/*": {
                "origins": app.config.get("CORS_ORIGINS", ["*"])
            }
        },
    )

    configure_logging(app)

    app.register_blueprint(health_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(checkout_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(admin_bp)

    @app.cli.command("seed")
    def seed_command():
        """Insert initial admin and sample product data."""
        seed_initial_data()
        print("Initial data seeding completed.")

    @app.errorhandler(HTTPException)
    def handle_http_exception(exc):
        message = exc.description if exc.description else exc.name
        payload = {
            "error": {
                "type": exc.name,
                "message": message,
            }
        }
        return payload, exc.code or 500

    @app.errorhandler(Exception)
    def handle_unexpected_error(exc):
        app.logger.exception("Unhandled application error", exc_info=exc)
        payload = {
            "error": {
                "type": "internal_server_error",
                "message": "An unexpected error occurred.",
            }
        }

        if app.config.get("DEBUG"):
            payload["error"]["details"] = str(exc)

        return payload, 500

    @app.get("/")
    def index():
        return {"message": "Zero-Touch Deployments API"}, 200

    return app
