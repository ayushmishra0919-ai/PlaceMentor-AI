from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from app.ai.resume_analyzer import analyze_resume_text, extract_text_from_file
from app.extensions import db
from app.models import (
    Certification,
    PlacementDrive,
    Project,
    ResumeRecord,
    Student,
    StudentSkill,
)
from app.services.eligibility import evaluate_student_for_drive
from app.services.security import (
    get_current_user,
    role_required,
    save_resume_file,
    validate_resume_file,
)
from app.utils.validators import is_valid_url, normalize_skill, parse_iso_date

students_bp = Blueprint("students", __name__, url_prefix="/api/students")


def _get_authorized_student(student_id: int | None = None):
    user = get_current_user()
    if not user:
        return None, (jsonify({"error": "Unauthorized."}), 401)
    if student_id is None:
        if user.role != "student" or not user.student:
            return None, (jsonify({"error": "Student profile not found for this account."}), 404)
        return user.student, None
    student = Student.query.get(student_id)
    if not student:
        return None, (jsonify({"error": "Student not found."}), 404)
    if user.role == "student" and student.user_id != user.id:
        return None, (jsonify({"error": "Forbidden. You can only access your own profile."}), 403)
    return student, None


@students_bp.route("", methods=["GET"])
@role_required("officer")
def list_students():
    """Officer directory with search, branch, CGPA, backlog & status filters."""
    search = (request.args.get("search") or "").strip().lower()
    branch = (request.args.get("branch") or "").strip().upper()
    status = (request.args.get("placement_status") or "").strip().lower()
    min_cgpa = request.args.get("min_cgpa")
    max_backlogs = request.args.get("max_backlogs")
    grad_year = request.args.get("graduation_year")

    query = Student.query
    if branch and branch != "ALL":
        query = query.filter(db.func.upper(Student.branch) == branch)
    if status and status != "all":
        query = query.filter(Student.placement_status == status)
    if min_cgpa not in (None, ""):
        try:
            query = query.filter(Student.cgpa >= float(min_cgpa))
        except ValueError:
            return jsonify({"error": "min_cgpa must be numeric."}), 400
    if max_backlogs not in (None, ""):
        try:
            query = query.filter(Student.active_backlogs <= int(max_backlogs))
        except ValueError:
            return jsonify({"error": "max_backlogs must be an integer."}), 400
    if grad_year not in (None, ""):
        try:
            query = query.filter(Student.graduation_year == int(grad_year))
        except ValueError:
            return jsonify({"error": "graduation_year must be an integer."}), 400

    students = query.order_by(Student.cgpa.desc()).all()
    if search:
        students = [
            s
            for s in students
            if search in (s.user.full_name or "").lower()
            or search in (s.user.email or "").lower()
            or search in (s.roll_number or "").lower()
            or any(search in sk.skill_name.lower() for sk in s.skills)
        ]

    return jsonify(
        {
            "students": [s.to_dict(include_details=True) for s in students],
            "total": len(students),
        }
    ), 200


@students_bp.route("/me", methods=["GET"])
@role_required("student")
def get_my_profile():
    student, err = _get_authorized_student()
    if err:
        return err
    return jsonify({"student": student.to_dict(include_details=True)}), 200


@students_bp.route("/<int:student_id>", methods=["GET"])
@jwt_required()
def get_student(student_id: int):
    student, err = _get_authorized_student(student_id)
    if err:
        return err
    return jsonify({"student": student.to_dict(include_details=True)}), 200


@students_bp.route("/me", methods=["PUT", "PATCH"])
@role_required("student")
def update_my_profile():
    student, err = _get_authorized_student()
    if err:
        return err
    return _apply_profile_update(student, request.get_json(silent=True) or {}, is_officer=False)


@students_bp.route("/<int:student_id>", methods=["PUT", "PATCH"])
@jwt_required()
def update_student(student_id: int):
    user = get_current_user()
    student, err = _get_authorized_student(student_id)
    if err:
        return err
    return _apply_profile_update(
        student, request.get_json(silent=True) or {}, is_officer=(user.role == "officer")
    )


def _apply_profile_update(student: Student, data: dict, is_officer: bool):
    if "full_name" in data and data["full_name"].strip():
        student.user.full_name = data["full_name"].strip()
    if "phone" in data:
        student.phone = (data.get("phone") or "").strip() or None
    if "college_name" in data and str(data["college_name"]).strip():
        student.college_name = str(data["college_name"]).strip()
    if "branch" in data and str(data["branch"]).strip():
        student.branch = str(data["branch"]).strip().upper()
    if "graduation_year" in data:
        try:
            gy = int(data["graduation_year"])
            if gy < 2015 or gy > 2035:
                raise ValueError
            student.graduation_year = gy
        except (TypeError, ValueError):
            return jsonify({"error": "Graduation year must be between 2015 and 2035."}), 400
    if "cgpa" in data:
        try:
            c = float(data["cgpa"])
            if c < 0.0 or c > 10.0:
                raise ValueError
            student.cgpa = round(c, 2)
        except (TypeError, ValueError):
            return jsonify({"error": "CGPA must be between 0.0 and 10.0."}), 400
    if "active_backlogs" in data:
        try:
            b = int(data["active_backlogs"])
            if b < 0 or b > 20:
                raise ValueError
            student.active_backlogs = b
        except (TypeError, ValueError):
            return jsonify({"error": "Active backlogs must be between 0 and 20."}), 400
    if "internship_count" in data:
        try:
            student.internship_count = max(0, int(data["internship_count"]))
        except (TypeError, ValueError):
            return jsonify({"error": "internship_count must be an integer."}), 400
    if "internship_months" in data:
        try:
            student.internship_months = max(0, int(data["internship_months"]))
        except (TypeError, ValueError):
            return jsonify({"error": "internship_months must be an integer."}), 400
    for pct_field in ("tenth_percentage", "twelfth_percentage"):
        if pct_field in data and data[pct_field] not in (None, ""):
            try:
                val = float(data[pct_field])
                if val < 0 or val > 100:
                    raise ValueError
                setattr(student, pct_field, round(val, 2))
            except (TypeError, ValueError):
                return jsonify({"error": f"{pct_field} must be between 0 and 100."}), 400
    if "bio" in data:
        student.bio = (data.get("bio") or "").strip() or None
    for url_field in ("linkedin_url", "github_url", "portfolio_url"):
        if url_field in data:
            val = (data.get(url_field) or "").strip()
            if val and not is_valid_url(val):
                return jsonify({"error": f"{url_field} must start with http:// or https://"}), 400
            setattr(student, url_field, val or None)

    # Only placement officers may manually override official placement outcomes.
    if is_officer:
        if "placement_status" in data and data["placement_status"] in ("unplaced", "in_process", "placed"):
            student.placement_status = data["placement_status"]
        if "placed_package_lpa" in data:
            student.placed_package_lpa = float(data["placed_package_lpa"]) if data["placed_package_lpa"] not in (None, "") else None
        if "placed_company_name" in data:
            student.placed_company_name = (data.get("placed_company_name") or "").strip() or None

    db.session.commit()
    return jsonify(
        {
            "message": "Profile updated successfully.",
            "student": student.to_dict(include_details=True),
        }
    ), 200


@students_bp.route("/me/skills", methods=["POST"])
@role_required("student")
def add_skill():
    student, err = _get_authorized_student()
    if err:
        return err
    data = request.get_json(silent=True) or {}
    skill_name = normalize_skill(data.get("skill_name"))
    category = (data.get("category") or "technical").strip().lower()
    proficiency = (data.get("proficiency") or "intermediate").strip().lower()
    if not skill_name:
        return jsonify({"error": "Skill name is required."}), 400
    if category not in ("technical", "soft", "tool", "domain"):
        category = "technical"
    if proficiency not in ("beginner", "intermediate", "advanced"):
        proficiency = "intermediate"

    existing = StudentSkill.query.filter(
        StudentSkill.student_id == student.id,
        db.func.lower(StudentSkill.skill_name) == skill_name.lower(),
    ).first()
    if existing:
        existing.category = category
        existing.proficiency = proficiency
        db.session.commit()
        return jsonify({"message": "Skill updated.", "skill": existing.to_dict()}), 200

    sk = StudentSkill(
        student_id=student.id,
        skill_name=skill_name,
        category=category,
        proficiency=proficiency,
    )
    db.session.add(sk)
    db.session.commit()
    return jsonify({"message": "Skill added.", "skill": sk.to_dict()}), 201


@students_bp.route("/me/skills/<int:skill_id>", methods=["DELETE"])
@role_required("student")
def delete_skill(skill_id: int):
    student, err = _get_authorized_student()
    if err:
        return err
    sk = StudentSkill.query.filter_by(id=skill_id, student_id=student.id).first()
    if not sk:
        return jsonify({"error": "Skill not found."}), 404
    db.session.delete(sk)
    db.session.commit()
    return jsonify({"message": "Skill removed."}), 200


@students_bp.route("/me/certifications", methods=["POST"])
@role_required("student")
def add_certification():
    student, err = _get_authorized_student()
    if err:
        return err
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    issuer = (data.get("issuer") or "").strip()
    if not title or not issuer:
        return jsonify({"error": "Certification title and issuer are required."}), 400
    cred_url = (data.get("credential_url") or "").strip() or None
    if cred_url and not is_valid_url(cred_url):
        return jsonify({"error": "Credential URL must start with http:// or https://"}), 400
    try:
        issue_date = parse_iso_date(data.get("issue_date"))
    except ValueError:
        return jsonify({"error": "issue_date must be YYYY-MM-DD."}), 400

    cert = Certification(
        student_id=student.id,
        title=title,
        issuer=issuer,
        issue_date=issue_date,
        credential_url=cred_url,
    )
    db.session.add(cert)
    db.session.commit()
    return jsonify({"message": "Certification added.", "certification": cert.to_dict()}), 201


@students_bp.route("/me/certifications/<int:cert_id>", methods=["DELETE"])
@role_required("student")
def delete_certification(cert_id: int):
    student, err = _get_authorized_student()
    if err:
        return err
    cert = Certification.query.filter_by(id=cert_id, student_id=student.id).first()
    if not cert:
        return jsonify({"error": "Certification not found."}), 404
    db.session.delete(cert)
    db.session.commit()
    return jsonify({"message": "Certification removed."}), 200


@students_bp.route("/me/projects", methods=["POST"])
@role_required("student")
def add_project():
    student, err = _get_authorized_student()
    if err:
        return err
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    description = (data.get("description") or "").strip()
    if not title or not description:
        return jsonify({"error": "Project title and description are required."}), 400
    project_url = (data.get("project_url") or "").strip() or None
    if project_url and not is_valid_url(project_url):
        return jsonify({"error": "Project URL must start with http:// or https://"}), 400
    proj = Project(
        student_id=student.id,
        title=title,
        description=description,
        tech_stack=(data.get("tech_stack") or "").strip() or None,
        project_url=project_url,
    )
    db.session.add(proj)
    db.session.commit()
    return jsonify({"message": "Project added.", "project": proj.to_dict()}), 201


@students_bp.route("/me/projects/<int:project_id>", methods=["DELETE"])
@role_required("student")
def delete_project(project_id: int):
    student, err = _get_authorized_student()
    if err:
        return err
    proj = Project.query.filter_by(id=project_id, student_id=student.id).first()
    if not proj:
        return jsonify({"error": "Project not found."}), 404
    db.session.delete(proj)
    db.session.commit()
    return jsonify({"message": "Project removed."}), 200


@students_bp.route("/me/resume", methods=["POST"])
@role_required("student")
def upload_resume():
    student, err = _get_authorized_student()
    if err:
        return err
    file_storage = request.files.get("resume") or request.files.get("file")
    ok, validation_err, ext = validate_resume_file(file_storage)
    if not ok:
        return jsonify({"error": validation_err}), 400

    stored_name, saved_path, size_bytes = save_resume_file(file_storage, ext)
    try:
        extracted_text = extract_text_from_file(saved_path, ext)
    except Exception as exc:
        return jsonify({"error": f"Failed to parse resume document: {str(exc)}"}), 400

    drive_id = request.form.get("drive_id")
    required_skills = None
    target_role = None
    if drive_id and str(drive_id).isdigit():
        drive = PlacementDrive.query.get(int(drive_id))
        if drive:
            required_skills = drive.skill_list()
            target_role = f"{drive.job_title} ({drive.company.name if drive.company else ''})"

    analysis = analyze_resume_text(extracted_text, required_skills=required_skills, target_role=target_role)

    # Mark previous resumes inactive
    for prev in student.resumes:
        prev.is_active = False

    record = ResumeRecord(
        student_id=student.id,
        original_filename=file_storage.filename[:250],
        stored_filename=stored_name,
        file_type=ext,
        file_size_bytes=size_bytes,
        extracted_text=extracted_text,
        analysis_json=analysis,
        is_active=True,
    )
    db.session.add(record)
    db.session.commit()

    return jsonify(
        {
            "message": "Resume uploaded and analyzed successfully.",
            "resume": record.to_dict(include_analysis=True),
        }
    ), 201


@students_bp.route("/me/resume", methods=["GET"])
@role_required("student")
def get_my_resume():
    student, err = _get_authorized_student()
    if err:
        return err
    resume = student.active_resume()
    if not resume:
        return jsonify({"resume": None}), 200
    return jsonify({"resume": resume.to_dict(include_analysis=True)}), 200


@students_bp.route("/me/dashboard-summary", methods=["GET"])
@role_required("student")
def student_dashboard_summary():
    student, err = _get_authorized_student()
    if err:
        return err
    open_drives = PlacementDrive.query.filter_by(status="open").all()
    eligible_count = 0
    for d in open_drives:
        if evaluate_student_for_drive(student, d)["eligible"]:
            eligible_count += 1
    apps = student.applications
    shortlisted = sum(1 for a in apps if a.status in ("shortlisted", "interviewing", "offered", "selected"))
    selected = sum(1 for a in apps if a.status in ("offered", "selected"))
    upcoming_rounds = []
    for a in apps:
        for r in a.rounds:
            if r.status in ("scheduled", "pending"):
                upcoming_rounds.append(
                    {
                        **r.to_dict(),
                        "company_name": a.drive.company.name if a.drive and a.drive.company else "",
                        "job_title": a.drive.job_title if a.drive else "",
                    }
                )
    active_resume = student.active_resume()
    return jsonify(
        {
            "student": student.to_dict(include_details=True),
            "stats": {
                "open_drives": len(open_drives),
                "eligible_drives": eligible_count,
                "applications_count": len(apps),
                "shortlisted_count": shortlisted,
                "selected_count": selected,
                "skills_count": len(student.skills),
                "projects_count": len(student.projects),
                "certifications_count": len(student.certifications),
                "resume_score": active_resume.analysis_json.get("resume_quality_score") if active_resume and active_resume.analysis_json else None,
            },
            "upcoming_rounds": upcoming_rounds[:6],
            "recent_applications": [a.to_dict(include_rounds=True, include_student=False) for a in sorted(apps, key=lambda x: x.applied_at, reverse=True)[:5]],
        }
    ), 200
