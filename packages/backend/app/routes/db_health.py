from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import text, inspect
from ..extensions import db
import logging

bp = Blueprint("db_health", __name__)
logger = logging.getLogger("finmind.db_health")


@bp.get("")
@jwt_required()
def health_check():
    """Return database health metrics - table sizes, index usage, slow query indicators."""
    uid = int(get_jwt_identity())

    try:
        inspector = inspect(db.engine)
        table_names = inspector.get_table_names()

        tables_info = []
        total_indexes = 0
        for tbl in table_names:
            indexes = inspector.get_indexes(tbl)
            total_indexes += len(indexes)
            tables_info.append(
                {
                    "name": tbl,
                    "index_count": len(indexes),
                    "indexes": [idx["name"] for idx in indexes],
                }
            )

        # Basic connectivity check
        db.session.execute(text("SELECT 1"))
        status = "healthy"
    except Exception as exc:
        logger.error("DB health check failed: %s", exc)
        return jsonify(status="unhealthy", error=str(exc)), 500

    logger.info("DB health check user=%s tables=%s indexes=%s", uid, len(table_names), total_indexes)
    return jsonify(
        status=status,
        table_count=len(table_names),
        total_indexes=total_indexes,
        tables=tables_info,
    )


@bp.get("/tables")
@jwt_required()
def list_tables():
    """List tables with row counts."""
    uid = int(get_jwt_identity())

    try:
        inspector = inspect(db.engine)
        table_names = inspector.get_table_names()

        result = []
        for tbl in table_names:
            try:
                row_count = db.session.execute(
                    text(f'SELECT COUNT(*) FROM "{tbl}"')
                ).scalar()
            except Exception:
                row_count = -1
            result.append({"name": tbl, "row_count": row_count})

        logger.info("DB tables list user=%s count=%s", uid, len(result))
        return jsonify(result)
    except Exception as exc:
        logger.error("DB tables list failed: %s", exc)
        return jsonify(error=str(exc)), 500
