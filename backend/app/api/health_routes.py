from datetime import datetime, timezone

from flask import Blueprint, jsonify
from sqlalchemy import text

from app.extensions import db

health_bp = Blueprint("health", __name__)


@health_bp.route("/healthz", methods=["GET"])
def healthz():
    return (
        jsonify(
            {
                "status": "ok",
                "service": "zero-touch-backend",
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        ),
        200,
    )


@health_bp.route("/readyz", methods=["GET"])
def readyz():
    try:
        db.session.execute(text("SELECT 1"))
        return (
            jsonify(
                {
                    "status": "ready",
                    "database": "connected",
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                }
            ),
            200,
        )
    except Exception:
        return (
            jsonify(
                {
                    "status": "not_ready",
                    "database": "disconnected",
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                }
            ),
            503,
        )
