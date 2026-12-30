from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from app.ai.recommender import recommend_drives_for_student
from app.extensions import db
from app.models import Application, PlacementDrive, RecruitmentRound
from app.services.eligibility import evaluate_student_for_drive
from app.services.security import get_current_user, role_required
from app.utils.validators import (
    VALID_APPLICATION_STATUSES,
    VALID_ROUND_STATUSES,
    parse_iso_datetime,
)

applications_bp = Blueprint("applications", __name__, url_prefix="/api/applications")


@applications_bp.route("", methods=["GET"])
@jwt_required()
def list_applications():
    user = get_current_user()
    status = (request.args.get("status") or "").strip().lower()
    drive_id = request.args.get("drive_id")
    company_id = request.args.get("company_id")

    query = Application.query
    if user.role == "student":
        if not user.student:
            return jsonify({"applications": [], "total": 0}), 200
        query = query.filter_by(student_id=user.student.id)

    if status and status != "all":
        query = query.filter(Application.status == status)
    if drive_id and str(drive_id).isdigit():
        query = query.filter(Application.drive_id == int(drive_id))

    apps = query.order_by(Application.applied_at.desc()).all()
    if company_id and str(company_id).isdigit():
        cid = int(company_id)
        apps = [a for a in apps if a.drive and a.drive.company_id == cid]

    return jsonify(
        {
            "applications": [
                a.to_dict(include_rounds=True, include_student=(user.role == "officer"))
                for a in apps
            ],
            "total": len(apps),
        }
    ), 200


@applications_bp.route("", methods=["POST"])
@role_required("student")
def apply_for_drive():
    user = get_current_user()
    student = user.student
    if not student:
        return jsonify({"error": "Student profile not found."}), 404

    data = request.get_json(silent=True) or {}
    drive_id = data.get("drive_id")
    if not drive_id or not str(drive_id).isdigit():
        return jsonify({"error": "A valid drive_id is required."}), 400

    drive = PlacementDrive.query.get(int(drive_id))
    if not drive:
        return jsonify({"error": "Placement drive not found."}), 404
    if drive.status != "open":
        return jsonify({"error": f"This drive is currently '{drive.status}' and not accepting applications."}), 400

    existing = Application.query.filter_by(student_id=student.id, drive_id=drive.id).first()
    if existing:
        return jsonify({"error": "You have already applied for this placement drive."}), 409

    elig = evaluate_student_for_drive(student, drive)
    if not elig["eligible"]:
        return jsonify(
            {
                "error": "You do not meet the eligibility criteria for this placement drive.",
                "eligibility": elig,
            }
        ), 400

    recs = recommend_drives_for_student(student, [drive])
    match_score = recs[0]["similarity_score"] if recs else elig["skill_match_percentage"]

    application = Application(
        student_id=student.id,
        drive_id=drive.id,
        status="applied",
        eligibility_status="eligible",
        match_score=match_score,
        remarks=(data.get("remarks") or "").strip() or None,
    )
    db.session.add(application)
    db.session.flush()

    # Create default initial round entry
    round_one = RecruitmentRound(
        application_id=application.id,
        round_number=1,
        round_name="Application Screening",
        status="pending",
    )
    db.session.add(round_one)

    if student.placement_status == "unplaced":
        student.placement_status = "in_process"

    db.session.commit()
    return jsonify(
        {
            "message": "Application submitted successfully.",
            "application": application.to_dict(include_rounds=True, include_student=False),
        }
    ), 201


@applications_bp.route("/<int:app_id>", methods=["GET"])
@jwt_required()
def get_application(app_id: int):
    user = get_current_user()
    application = Application.query.get(app_id)
    if not application:
        return jsonify({"error": "Application not found."}), 404
    if user.role == "student" and (not user.student or application.student_id != user.student.id):
        return jsonify({"error": "Forbidden."}), 403
    return jsonify({"application": application.to_dict(include_rounds=True)}), 200


@applications_bp.route("/<int:app_id>/status", methods=["PUT", "PATCH"])
@role_required("officer")
def update_application_status(app_id: int):
    application = Application.query.get(app_id)
    if not application:
        return jsonify({"error": "Application not found."}), 404
    data = request.get_json(silent=True) or {}
    new_status = (data.get("status") or "").strip().lower()
    if new_status not in VALID_APPLICATION_STATUSES:
        return jsonify(
            {"error": f"Invalid status. Allowed: {', '.join(sorted(VALID_APPLICATION_STATUSES))}"}
        ), 400

    application.status = new_status
    if "remarks" in data:
        application.remarks = (data.get("remarks") or "").strip() or None
    if "offered_package_lpa" in data and data["offered_package_lpa"] not in (None, ""):
        application.offered_package_lpa = round(float(data["offered_package_lpa"]), 2)

    student = application.student
    if new_status in ("selected", "offered"):
        pkg = application.offered_package_lpa or (application.drive.package_lpa if application.drive else None)
        application.offered_package_lpa = pkg
        student.placement_status = "placed"
        if not student.placed_package_lpa or (pkg and pkg >= student.placed_package_lpa):
            student.placed_package_lpa = pkg
            student.placed_company_name = (
                application.drive.company.name if application.drive and application.drive.company else None
            )
    elif new_status in ("shortlisted", "interviewing") and student.placement_status != "placed":
        student.placement_status = "in_process"

    db.session.commit()
    return jsonify(
        {
            "message": f"Application status updated to '{new_status}'.",
            "application": application.to_dict(include_rounds=True, include_student=True),
        }
    ), 200


@applications_bp.route("/<int:app_id>/rounds", methods=["POST"])
@role_required("officer")
def add_recruitment_round(app_id: int):
    application = Application.query.get(app_id)
    if not application:
        return jsonify({"error": "Application not found."}), 404
    data = request.get_json(silent=True) or {}
    round_name = (data.get("round_name") or "").strip()
    if not round_name:
        return jsonify({"error": "round_name is required."}), 400

    round_status = (data.get("status") or "scheduled").strip().lower()
    if round_status not in VALID_ROUND_STATUSES:
        return jsonify({"error": f"Invalid round status. Allowed: {', '.join(sorted(VALID_ROUND_STATUSES))}"}), 400

    try:
        scheduled_date = parse_iso_datetime(data.get("scheduled_date"))
    except ValueError:
        return jsonify({"error": "Invalid scheduled_date format. Use ISO date or datetime."}), 400

    next_number = data.get("round_number") or (len(application.rounds) + 1)
    rr = RecruitmentRound(
        application_id=application.id,
        round_number=int(next_number),
        round_name=round_name,
        scheduled_date=scheduled_date,
        status=round_status,
        feedback=(data.get("feedback") or "").strip() or None,
    )
    db.session.add(rr)
    if application.status in ("applied", "shortlisted"):
        application.status = "interviewing"
    db.session.commit()
    return jsonify(
        {
            "message": "Interview round added.",
            "round": rr.to_dict(),
            "application": application.to_dict(include_rounds=True, include_student=True),
        }
    ), 201


@applications_bp.route("/rounds/<int:round_id>", methods=["PUT", "PATCH"])
@role_required("officer")
def update_recruitment_round(round_id: int):
    rr = RecruitmentRound.query.get(round_id)
    if not rr:
        return jsonify({"error": "Recruitment round not found."}), 404
    data = request.get_json(silent=True) or {}
    if "status" in data:
        st = (data["status"] or "").strip().lower()
        if st not in VALID_ROUND_STATUSES:
            return jsonify({"error": "Invalid round status."}), 400
        rr.status = st
    if "round_name" in data and str(data["round_name"]).strip():
        rr.round_name = str(data["round_name"]).strip()
    if "feedback" in data:
        rr.feedback = (data.get("feedback") or "").strip() or None
    if "scheduled_date" in data:
        rr.scheduled_date = parse_iso_datetime(data["scheduled_date"]) if data["scheduled_date"] else None
    db.session.commit()
    return jsonify({"message": "Round updated.", "round": rr.to_dict()}), 200
