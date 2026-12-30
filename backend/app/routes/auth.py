from datetime import timedelta
from flask import Blueprint, jsonify, request
from flask_jwt_extended import (
    create_access_token,
    get_jwt,
    jwt_required,
)
from app.extensions import REVOKED_JTIS, db
from app.models import PasswordResetToken, PlacementOfficer, Student, User, utcnow
from app.services.security import generate_reset_token, get_current_user, hash_reset_token
from app.utils.validators import is_valid_email, validate_password

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
    """Student self-registration with input validation & duplicate prevention."""
    data = request.get_json(silent=True) or {}
    full_name = (data.get("full_name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    roll_number = (data.get("roll_number") or "").strip().upper()
    branch = (data.get("branch") or "CSE").strip().upper()
    graduation_year = data.get("graduation_year", 2026)
    cgpa = data.get("cgpa", 0.0)
    active_backlogs = data.get("active_backlogs", 0)
    college_name = (data.get("college_name") or "PlaceMentor Institute of Technology").strip()
    phone = (data.get("phone") or "").strip() or None

    if not full_name:
        return jsonify({"error": "Full name is required."}), 400
    if not is_valid_email(email):
        return jsonify({"error": "A valid email address is required."}), 400
    pw_ok, pw_err = validate_password(password)
    if not pw_ok:
        return jsonify({"error": pw_err}), 400
    if not roll_number:
        return jsonify({"error": "Roll number is required."}), 400

    try:
        graduation_year = int(graduation_year)
        if graduation_year < 2015 or graduation_year > 2035:
            raise ValueError
    except (TypeError, ValueError):
        return jsonify({"error": "Graduation year must be a valid year (2015-2035)."}), 400

    try:
        cgpa = float(cgpa)
        if cgpa < 0.0 or cgpa > 10.0:
            raise ValueError
    except (TypeError, ValueError):
        return jsonify({"error": "CGPA must be between 0.0 and 10.0."}), 400

    try:
        active_backlogs = int(active_backlogs)
        if active_backlogs < 0 or active_backlogs > 20:
            raise ValueError
    except (TypeError, ValueError):
        return jsonify({"error": "Active backlogs must be a non-negative integer."}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "An account with this email already exists."}), 409
    if Student.query.filter_by(roll_number=roll_number).first():
        return jsonify({"error": "A student with this roll number already exists."}), 409

    # Note: Public registration is strictly for students (prevents privilege escalation).
    user = User(email=email, full_name=full_name, role="student")
    user.set_password(password)
    db.session.add(user)
    db.session.flush()

    student = Student(
        user_id=user.id,
        roll_number=roll_number,
        phone=phone,
        college_name=college_name,
        branch=branch,
        graduation_year=graduation_year,
        cgpa=round(cgpa, 2),
        active_backlogs=active_backlogs,
    )
    db.session.add(student)
    db.session.commit()

    token = create_access_token(
        identity=str(user.id),
        additional_claims={"role": user.role, "email": user.email},
    )
    return jsonify(
        {
            "message": "Student account created successfully.",
            "access_token": token,
            "user": user.to_dict(include_profile=True),
        }
    ), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "Email and password are required."}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid email or password."}), 401
    if not user.is_active:
        return jsonify({"error": "This account has been deactivated."}), 403

    token = create_access_token(
        identity=str(user.id),
        additional_claims={"role": user.role, "email": user.email},
    )
    return jsonify(
        {
            "message": "Login successful.",
            "access_token": token,
            "user": user.to_dict(include_profile=True),
        }
    ), 200


@auth_bp.route("/logout", methods=["POST"])
@jwt_required()
def logout():
    jti = get_jwt().get("jti")
    if jti:
        REVOKED_JTIS.add(jti)
    return jsonify({"message": "Logged out successfully."}), 200


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    user = get_current_user()
    if not user:
        return jsonify({"error": "User not found."}), 404
    return jsonify({"user": user.to_dict(include_profile=True)}), 200


@auth_bp.route("/forgot-password", methods=["POST"])
def forgot_password():
    """Generate a hashed, expiring one-time reset token.

    In production, send the raw token via transactional email instead of
    returning it in the API response.
    """
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    if not is_valid_email(email):
        return jsonify({"error": "Please provide a valid email address."}), 400

    user = User.query.filter_by(email=email).first()
    resp = {
        "message": "If an account exists for that email, password reset instructions have been prepared."
    }
    if user:
        raw_token, token_hash = generate_reset_token()
        prt = PasswordResetToken(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=utcnow() + timedelta(minutes=30),
        )
        db.session.add(prt)
        db.session.commit()
        # Local/academic dev disclosure: no SMTP configured, so surface token preview
        resp["dev_reset_token"] = raw_token
        resp["dev_note"] = "SMTP email delivery is not configured in local mode. Use dev_reset_token on the Reset Password page."
    return jsonify(resp), 200


@auth_bp.route("/reset-password", methods=["POST"])
def reset_password():
    data = request.get_json(silent=True) or {}
    raw_token = (data.get("token") or "").strip()
    new_password = data.get("new_password") or ""

    if not raw_token:
        return jsonify({"error": "Reset token is required."}), 400
    pw_ok, pw_err = validate_password(new_password)
    if not pw_ok:
        return jsonify({"error": pw_err}), 400

    token_hash = hash_reset_token(raw_token)
    record = PasswordResetToken.query.filter_by(token_hash=token_hash).first()
    if not record or record.used_at is not None:
        return jsonify({"error": "Invalid or already used reset token."}), 400
    if record.expires_at < utcnow():
        return jsonify({"error": "Reset token has expired. Please request a new one."}), 400

    user = User.query.get(record.user_id)
    if not user:
        return jsonify({"error": "Account not found."}), 404

    user.set_password(new_password)
    record.used_at = utcnow()
    db.session.commit()
    return jsonify({"message": "Password reset successfully. You can now sign in."}), 200
