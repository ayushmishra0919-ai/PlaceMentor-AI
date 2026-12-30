from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from app.extensions import db
from app.models import Application, Company, PlacementDrive, Student
from app.services.eligibility import evaluate_student_for_drive
from app.services.security import get_current_user, role_required
from app.utils.validators import parse_iso_date, parse_list_field

drives_bp = Blueprint("drives", __name__, url_prefix="/api/drives")


@drives_bp.route("", methods=["GET"])
@jwt_required()
def list_drives():
    user = get_current_user()
    status = (request.args.get("status") or "").strip().lower()
    search = (request.args.get("search") or "").strip().lower()
    company_id = request.args.get("company_id")
    eligible_only = request.args.get("eligible_only", "").lower() == "true"

    query = PlacementDrive.query
    if status and status != "all":
        query = query.filter(PlacementDrive.status == status)
    if company_id and str(company_id).isdigit():
        query = query.filter(PlacementDrive.company_id == int(company_id))

    drives = query.order_by(PlacementDrive.created_at.desc()).all()
    if search:
        drives = [
            d
            for d in drives
            if search in (d.job_title or "").lower()
            or search in (d.company.name if d.company else "").lower()
            or search in (d.required_skills or "").lower()
            or search in (d.location or "").lower()
        ]

    student = user.student if user and user.role == "student" else None
    applied_drive_ids = set()
    app_status_map = {}
    if student:
        for a in Application.query.filter_by(student_id=student.id).all():
            applied_drive_ids.add(a.drive_id)
            app_status_map[a.drive_id] = a.status

    results = []
    for d in drives:
        item = d.to_dict(include_stats=True)
        if student:
            elig = evaluate_student_for_drive(student, d)
            item["eligibility"] = elig
            item["has_applied"] = d.id in applied_drive_ids
            item["application_status"] = app_status_map.get(d.id)
            if eligible_only and not elig["eligible"]:
                continue
        results.append(item)

    return jsonify({"drives": results, "total": len(results)}), 200


@drives_bp.route("/<int:drive_id>", methods=["GET"])
@jwt_required()
def get_drive(drive_id: int):
    drive = PlacementDrive.query.get(drive_id)
    if not drive:
        return jsonify({"error": "Placement drive not found."}), 404
    data = drive.to_dict(include_stats=True)
    user = get_current_user()
    if user and user.role == "student" and user.student:
        data["eligibility"] = evaluate_student_for_drive(user.student, drive)
        existing = Application.query.filter_by(student_id=user.student.id, drive_id=drive.id).first()
        data["has_applied"] = bool(existing)
        data["application_status"] = existing.status if existing else None
    return jsonify({"drive": data}), 200


@drives_bp.route("", methods=["POST"])
@role_required("officer")
def create_drive():
    data = request.get_json(silent=True) or {}
    company_id = data.get("company_id")
    job_title = (data.get("job_title") or "").strip()
    if not company_id or not Company.query.get(company_id):
        return jsonify({"error": "A valid company_id is required."}), 400
    if not job_title:
        return jsonify({"error": "Job title is required."}), 400

    try:
        package_lpa = float(data.get("package_lpa", 0))
        if package_lpa <= 0:
            raise ValueError
    except (TypeError, ValueError):
        return jsonify({"error": "Package (LPA) must be a positive number."}), 400

    try:
        min_cgpa = float(data.get("min_cgpa", 6.0))
        if min_cgpa < 0 or min_cgpa > 10:
            raise ValueError
    except (TypeError, ValueError):
        return jsonify({"error": "Minimum CGPA must be between 0 and 10."}), 400

    try:
        max_backlogs = int(data.get("max_backlogs", 0))
        if max_backlogs < 0:
            raise ValueError
    except (TypeError, ValueError):
        return jsonify({"error": "Maximum backlogs must be a non-negative integer."}), 400

    try:
        deadline = parse_iso_date(data.get("application_deadline"))
        if not deadline:
            raise ValueError
    except ValueError:
        return jsonify({"error": "Valid application_deadline (YYYY-MM-DD) is required."}), 400

    try:
        drive_date = parse_iso_date(data.get("drive_date"))
    except ValueError:
        return jsonify({"error": "drive_date must be YYYY-MM-DD."}), 400

    branches = parse_list_field(data.get("eligible_branches")) or ["CSE", "IT"]
    years = parse_list_field(data.get("eligible_grad_years")) or ["2026"]
    skills = parse_list_field(data.get("required_skills"))

    user = get_current_user()
    drive = PlacementDrive(
        company_id=int(company_id),
        job_title=job_title,
        job_type=(data.get("job_type") or "full_time").strip().lower(),
        package_lpa=round(package_lpa, 2),
        location=(data.get("location") or "Bengaluru, India").strip(),
        academic_year=(data.get("academic_year") or "2025-26").strip(),
        min_cgpa=round(min_cgpa, 2),
        max_backlogs=max_backlogs,
        eligible_branches=", ".join(b.upper() for b in branches),
        eligible_grad_years=", ".join(str(y) for y in years),
        required_skills=", ".join(skills),
        job_description=(data.get("job_description") or f"Opportunity for {job_title}.").strip(),
        application_deadline=deadline,
        drive_date=drive_date,
        openings=max(1, int(data.get("openings", 1))),
        status=(data.get("status") or "open").strip().lower(),
        created_by=user.id if user else None,
    )
    db.session.add(drive)
    db.session.commit()
    return jsonify({"message": "Placement drive created successfully.", "drive": drive.to_dict(include_stats=True)}), 201


@drives_bp.route("/<int:drive_id>", methods=["PUT", "PATCH"])
@role_required("officer")
def update_drive(drive_id: int):
    drive = PlacementDrive.query.get(drive_id)
    if not drive:
        return jsonify({"error": "Placement drive not found."}), 404
    data = request.get_json(silent=True) or {}

    if "job_title" in data and str(data["job_title"]).strip():
        drive.job_title = str(data["job_title"]).strip()
    if "job_type" in data and data["job_type"] in ("full_time", "internship", "ppo"):
        drive.job_type = data["job_type"]
    if "package_lpa" in data:
        drive.package_lpa = round(float(data["package_lpa"]), 2)
    if "location" in data and str(data["location"]).strip():
        drive.location = str(data["location"]).strip()
    if "academic_year" in data and str(data["academic_year"]).strip():
        drive.academic_year = str(data["academic_year"]).strip()
    if "min_cgpa" in data:
        val = float(data["min_cgpa"])
        if val < 0 or val > 10:
            return jsonify({"error": "min_cgpa must be between 0 and 10."}), 400
        drive.min_cgpa = round(val, 2)
    if "max_backlogs" in data:
        drive.max_backlogs = max(0, int(data["max_backlogs"]))
    if "eligible_branches" in data:
        drive.eligible_branches = ", ".join(b.upper() for b in parse_list_field(data["eligible_branches"]))
    if "eligible_grad_years" in data:
        drive.eligible_grad_years = ", ".join(parse_list_field(data["eligible_grad_years"]))
    if "required_skills" in data:
        drive.required_skills = ", ".join(parse_list_field(data["required_skills"]))
    if "job_description" in data:
        drive.job_description = (data.get("job_description") or "").strip()
    if "application_deadline" in data and data["application_deadline"]:
        drive.application_deadline = parse_iso_date(data["application_deadline"])
    if "drive_date" in data:
        drive.drive_date = parse_iso_date(data["drive_date"]) if data["drive_date"] else None
    if "openings" in data:
        drive.openings = max(1, int(data["openings"]))
    if "status" in data and data["status"] in ("open", "closed", "completed", "draft"):
        drive.status = data["status"]

    db.session.commit()
    return jsonify({"message": "Placement drive updated successfully.", "drive": drive.to_dict(include_stats=True)}), 200


@drives_bp.route("/<int:drive_id>", methods=["DELETE"])
@role_required("officer")
def delete_drive(drive_id: int):
    drive = PlacementDrive.query.get(drive_id)
    if not drive:
        return jsonify({"error": "Placement drive not found."}), 404
    db.session.delete(drive)
    db.session.commit()
    return jsonify({"message": "Placement drive deleted successfully."}), 200


@drives_bp.route("/<int:drive_id>/eligibility", methods=["GET"])
@jwt_required()
def check_drive_eligibility(drive_id: int):
    """For students: evaluate own eligibility. For officers: evaluate all students."""
    drive = PlacementDrive.query.get(drive_id)
    if not drive:
        return jsonify({"error": "Placement drive not found."}), 404
    user = get_current_user()
    if user.role == "student":
        if not user.student:
            return jsonify({"error": "Student profile not found."}), 404
        result = evaluate_student_for_drive(user.student, drive)
        return jsonify({"drive_id": drive.id, "eligibility": result}), 200

    # Officer view: full eligible vs ineligible breakdown
    students = Student.query.order_by(Student.cgpa.desc()).all()
    eligible_students = []
    ineligible_students = []
    for s in students:
        res = evaluate_student_for_drive(s, drive)
        entry = {
            **s.to_dict(include_details=False),
            "skills": s.skill_names(),
            "eligibility": res,
        }
        if res["eligible"]:
            eligible_students.append(entry)
        else:
            ineligible_students.append(entry)

    return jsonify(
        {
            "drive": drive.to_dict(include_stats=True),
            "summary": {
                "total_students": len(students),
                "eligible_count": len(eligible_students),
                "ineligible_count": len(ineligible_students),
            },
            "eligible_students": eligible_students,
            "ineligible_students": ineligible_students,
        }
    ), 200
