from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager

db = SQLAlchemy()
jwt = JWTManager()

# In-memory revoked token JTI set (suitable for single-instance deployment;
# swap with Redis in multi-worker production environments).
REVOKED_JTIS: set[str] = set()
