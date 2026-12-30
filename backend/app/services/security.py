import hashlib
import os
import secrets
import uuid
from functools import wraps
from pathlib import Path
from flask import current_app, jsonify
from flask_jwt_extended import get_jwt, get_jwt_identity, verify_jwt_in_request
from werkzeug.utils import secure_filename
from app.models import User


def get_current_user() -> User | None:
    try:
        user_id = int(get_jwt_identity())
    except (TypeError, ValueError):
        return None
    return User.query.get(user_id)


def role_required(*roles: str):
    """Enforce JWT auth and restrict endpoint access to specified roles."""

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            user = get_current_user()
            if not user or not user.is_active:
                return jsonify({"error": "Account not found or inactive."}), 401
            role = claims.get("role") or user.role
            if role not in roles:
                return jsonify(
                    {
                        "error": f"Forbidden. Required role: {', '.join(roles)}.",
                        "your_role": role,
                    }
                ), 403
            return fn(*args, **kwargs)

        return wrapper

    return decorator


def generate_reset_token() -> tuple[str, str]:
    raw_token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
    return raw_token, token_hash


def hash_reset_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def validate_resume_file(file_storage) -> tuple[bool, str, str]:
    """Validate uploaded resume extension, filename safety, and magic bytes."""
    if not file_storage or not file_storage.filename:
        return False, "No file selected.", ""
    safe_name = secure_filename(file_storage.filename)
    if "." not in safe_name:
        return False, "File must have a .pdf or .docx extension.", ""
    ext = safe_name.rsplit(".", 1)[1].lower()
    allowed = current_app.config.get("ALLOWED_RESUME_EXTENSIONS", {"pdf", "docx"})
    if ext not in allowed:
        return False, f"Unsupported file type '.{ext}'. Only PDF and DOCX files are allowed.", ""

    stream = file_storage.stream
    pos = stream.tell()
    header = stream.read(8)
    stream.seek(pos)

    if ext == "pdf" and not header.startswith(b"%PDF"):
        return False, "Invalid PDF file signature. Please upload a valid PDF document.", ""
    if ext == "docx" and not header.startswith(b"PK\x03\x04"):
        return False, "Invalid DOCX file signature. Please upload a valid DOCX document.", ""

    return True, "", ext


def save_resume_file(file_storage, ext: str) -> tuple[str, str, int]:
    """Persist uploaded resume under a randomized filename inside UPLOAD_FOLDER."""
    upload_dir = Path(current_app.config["UPLOAD_FOLDER"])
    upload_dir.mkdir(parents=True, exist_ok=True)
    stored_name = f"{uuid.uuid4().hex}.{ext}"
    dest = upload_dir / stored_name
    file_storage.save(str(dest))
    size_bytes = os.path.getsize(dest)
    return stored_name, str(dest), size_bytes
