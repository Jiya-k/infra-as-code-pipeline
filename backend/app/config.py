
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy.engine import URL
from sqlalchemy.pool import StaticPool

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
ENV_PATH = ROOT_DIR / ".env"

if ENV_PATH.exists():
    load_dotenv(ENV_PATH)


def get_database_url():
    """Build the database connection URL."""

    database_url = os.getenv("DATABASE_URL")

    if database_url:
        return database_url

    db_host = os.getenv("DB_HOST")
    db_username = os.getenv("DB_USERNAME")
    db_password = os.getenv("DB_PASSWORD")

    if db_host and db_username and db_password:
        return URL.create(
            drivername="postgresql+psycopg2",
            username=db_username,
            password=db_password,
            host=db_host,
            port=int(os.getenv("DB_PORT", "5432")),
            database=os.getenv("DB_NAME", "zero_touch"),
        )

    # Local development fallback
    return "sqlite:///" + str(ROOT_DIR / "backend" / "app.db")


class BaseConfig:
    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "zero-touch-secret-key-change-in-production-1234567890",
    )

    JWT_SECRET_KEY = os.getenv(
        "JWT_SECRET_KEY",
        "zero-touch-jwt-secret-key-change-in-production-1234567890",
    )

    SQLALCHEMY_DATABASE_URI = get_database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JSON_SORT_KEYS = False

    CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS", "http://localhost:5173"
        ).split(",")
        if origin.strip()
    ]

    PORT = int(os.getenv("PORT", "5000"))

    @staticmethod
    def init_app(app):
        pass


class DevelopmentConfig(BaseConfig):
    DEBUG = True
    TESTING = False


class TestingConfig(BaseConfig):
    DEBUG = False
    TESTING = True

    SQLALCHEMY_DATABASE_URI = os.getenv(
        "TEST_DATABASE_URL", "sqlite:///:memory:"
    )

    SQLALCHEMY_ENGINE_OPTIONS = {
        "connect_args": {"check_same_thread": False},
        "poolclass": StaticPool,
    }

    JWT_SECRET_KEY = os.getenv(
        "JWT_SECRET_KEY", "test-secret-key"
    )


class ProductionConfig(BaseConfig):
    DEBUG = False
    TESTING = False

    # No hardcoded fallback for production signing keys
    SECRET_KEY = os.getenv("SECRET_KEY")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")

    @staticmethod
    def init_app(app):
        if not app.config.get("SECRET_KEY"):
            raise RuntimeError(
                "SECRET_KEY must be configured in production"
            )

        if not app.config.get("JWT_SECRET_KEY"):
            raise RuntimeError(
                "JWT_SECRET_KEY must be configured in production"
            )

        database_uri = app.config.get(
            "SQLALCHEMY_DATABASE_URI", ""
        )

        if database_uri.drivername.startswith("sqlite"):
            raise RuntimeError(
                "Production must use PostgreSQL, not SQLite"
            )


config = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}


def get_config_name(config_name=None):
    if config_name is None:
        config_name = os.getenv(
            "APP_ENV",
            os.getenv("FLASK_ENV", "development"),
        )

    return config_name.lower()
