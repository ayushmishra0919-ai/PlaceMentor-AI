from flask import Blueprint, current_app, jsonify, request
from flask_jwt_extended import jwt_required
from app.config import get_llm_status
from app.ai.chatbot import answer_placement_question
from app.ai.interview_prep import AVAILABLE_DOMAINS, generate_interview_questions
from app.ai.predictor import predict_placement, train_and_evaluate
from app.ai.recommender import recommend_drives_for_student
from app.ai.resume_analyzer import analyze_resume_text, extract_text_from_file
from app.ai.skill_gap import ROLE_DEFAULT_SKILLS, generate_skill_gap_analysis
from app.extensions import db
from app.models import (
    AIRecommendation,
    PlacementDrive,
    ResumeRecord,
    SkillGapReport,
    Student,
)
from app.services.security import (
    get_current_user,
    save_resume_file,
    validate_resume_file,
)
from app.utils.validators import parse_list_field

ai_bp = Blueprint("ai", __name__, url_prefix="/api/ai")


def _resolve_target_student(requested_id=None):
    user = get_current_user()
    if not user:
        return None
    if user.role == "student":
        return user.student
    # Officer can optionally inspect a specific student or default to the first demo student
    if requested_id and str(requested_id).isdigit():
        return Student.query.get(int(requested_id))
    return None


@ai_bp.route("/status", methods=["GET"])
@jwt_required()
def ai_status():
    return jsonify(
        {
            "llm": get_llm_status(current_app.config),
            "modules": [
                {"id": "resume_analyzer", "name": "AI Resume Analyzer", "engine": "NLP + Regex/Section Extraction (PDF/DOCX)"},
                {"id": "recommender", "name": "Job Recommendation Engine", "engine": "Scikit-learn TF-IDF + Cosine Similarity"},
                {"id": "skill_gap", "name": "Skill Gap Analyzer", "engine": "Canonical Skill Mapping + Priority Roadmap"},
                {"id": "chatbot", "name": "Placement Assistant Chatbot", "engine": "LLM API or Local Knowledge + DB Retrieval"},
                {"id": "interview_prep", "name": "Interview Preparation", "engine": "LLM API or Structured Question Bank"},
                {"id": "predictor", "name": "Placement Prediction ML", "engine": "Scikit-learn RandomForest Pipeline"},
            ],
            "interview_domains": AVAILABLE_DOMAINS,
            "target_role_presets": list(ROLE_DEFAULT_SKILLS.keys()),
        }
    ), 200


@ai_bp.route("/resume-analyze", methods=["POST"])
@jwt_required()
def resume_analyze():
    """Analyze an uploaded PDF/DOCX resume or raw pasted text against optional drive."""
    user = get_current_user()
    student = user.student if user and user.role == "student" else None

    drive_id = request.form.get("drive_id")
    raw_text = None
    required_skills = None
    target_role = None

    if request.content_type and "application/json" in request.content_type:
        body = request.get_json(silent=True) or {}
        raw_text = (body.get("resume_text") or "").strip()
        drive_id = body.get("drive_id")
        required_skills = parse_list_field(body.get("required_skills")) or None
        target_role = (body.get("target_role") or "").strip() or None
    else:
        required_skills = parse_list_field(request.form.get("required_skills")) or None
        target_role = (request.form.get("target_role") or "").strip() or None

    if drive_id and str(drive_id).isdigit():
        drive = PlacementDrive.query.get(int(drive_id))
        if drive:
            required_skills = drive.skill_list()
            target_role = f"{drive.job_title} ({drive.company.name if drive.company else ''})"

    file_storage = request.files.get("resume") or request.files.get("file")
    if file_storage:
        ok, err_msg, ext = validate_resume_file(file_storage)
        if not ok:
            return jsonify({"error": err_msg}), 400
        stored_name, saved_path, size_bytes = save_resume_file(file_storage, ext)
        try:
            extracted_text = extract_text_from_file(saved_path, ext)
        except Exception as exc:
            return jsonify({"error": f"Could not extract text from file: {str(exc)}"}), 400

        analysis = analyze_resume_text(extracted_text, required_skills=required_skills, target_role=target_role)
        saved_record = None
        if student:
            for prev in student.resumes:
                prev.is_active = False
            saved_record = ResumeRecord(
                student_id=student.id,
                original_filename=file_storage.filename[:250],
                stored_filename=stored_name,
                file_type=ext,
                file_size_bytes=size_bytes,
                extracted_text=extracted_text,
                analysis_json=analysis,
                is_active=True,
            )
            db.session.add(saved_record)
            db.session.commit()

        return jsonify(
            {
                "analysis": analysis,
                "filename": file_storage.filename,
                "saved_resume_id": saved_record.id if saved_record else None,
            }
        ), 200

    if raw_text:
        analysis = analyze_resume_text(raw_text, required_skills=required_skills, target_role=target_role)
        return jsonify({"analysis": analysis, "source": "text_input"}), 200

    # Fall back to analyzing the student's previously uploaded active resume
    if student and student.active_resume() and student.active_resume().extracted_text:
        rec = student.active_resume()
        analysis = analyze_resume_text(rec.extracted_text, required_skills=required_skills, target_role=target_role)
        rec.analysis_json = analysis
        db.session.commit()
        return jsonify({"analysis": analysis, "filename": rec.original_filename, "saved_resume_id": rec.id}), 200

    return jsonify({"error": "Please upload a PDF/DOCX resume or provide resume text to analyze."}), 400


@ai_bp.route("/recommendations", methods=["GET"])
@jwt_required()
def get_recommendations():
    student = _resolve_target_student(request.args.get("student_id"))
    if not student:
        return jsonify(
            {
                "recommendations": [],
                "message": "Select a student (officer) or sign in as a student to generate personalized recommendations.",
            }
        ), 200

    drives = PlacementDrive.query.filter_by(status="open").all()
    if not drives:
        return jsonify({"recommendations": [], "message": "No open placement drives available."}), 200

    recs = recommend_drives_for_student(student, drives)

    # Persist latest recommendations cleanly
    AIRecommendation.query.filter_by(student_id=student.id).delete()
    for r in recs[:10]:
        db.session.add(
            AIRecommendation(
                student_id=student.id,
                drive_id=r["drive_id"],
                similarity_score=r["similarity_score"],
                matching_skills=", ".join(r["matching_skills"]),
                missing_skills=", ".join(r["missing_skills"]),
                eligibility_status=r["eligibility_status"],
                explanation=r["explanation"],
            )
        )
    db.session.commit()

    return jsonify(
        {
            "student": {"id": student.id, "name": student.user.full_name, "branch": student.branch, "skills": student.skill_names()},
            "method": "TF-IDF Vectorization + Cosine Similarity (45%) + Required Skill Overlap (55%)",
            "disclaimer": "Match percentage reflects profile-to-job similarity, NOT actual selection probability.",
            "recommendations": recs,
        }
    ), 200


@ai_bp.route("/skill-gap", methods=["POST"])
@jwt_required()
def skill_gap():
    data = request.get_json(silent=True) or {}
    student = _resolve_target_student(data.get("student_id"))
    if not student:
        return jsonify({"error": "A valid student profile is required for skill gap analysis."}), 400

    drive_id = data.get("drive_id")
    target_role = (data.get("target_role") or "").strip()
    required_skills = parse_list_field(data.get("required_skills")) or None

    drive = None
    if drive_id and str(drive_id).isdigit():
        drive = PlacementDrive.query.get(int(drive_id))
        if drive:
            target_role = f"{drive.job_title} ({drive.company.name if drive.company else ''})"
            required_skills = drive.skill_list()

    if not target_role:
        target_role = "Software Developer"

    analysis = generate_skill_gap_analysis(student, target_role=target_role, required_skills=required_skills)

    report = SkillGapReport(
        student_id=student.id,
        drive_id=drive.id if drive else None,
        target_role=target_role,
        matched_skills=", ".join(analysis["matched_skills"]),
        missing_skills=", ".join(analysis["missing_skills"]),
        skills_to_improve=", ".join(analysis["skills_to_improve"]),
        learning_priorities_json=analysis["learning_priorities"],
        readiness_score=analysis["readiness_score"],
        summary=analysis["summary"],
    )
    db.session.add(report)
    db.session.commit()

    return jsonify({"report": report.to_dict(), "analysis": analysis}), 200


@ai_bp.route("/skill-gap/history", methods=["GET"])
@jwt_required()
def skill_gap_history():
    student = _resolve_target_student(request.args.get("student_id"))
    if not student:
        return jsonify({"reports": []}), 200
    reports = (
        SkillGapReport.query.filter_by(student_id=student.id)
        .order_by(SkillGapReport.created_at.desc())
        .limit(10)
        .all()
    )
    return jsonify({"reports": [r.to_dict() for r in reports]}), 200


@ai_bp.route("/chat", methods=["POST"])
@jwt_required()
def chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify({"error": "Message cannot be empty."}), 400
    user = get_current_user()
    student = user.student if user and user.role == "student" else None
    result = answer_placement_question(message, student=student)
    return jsonify(result), 200


@ai_bp.route("/interview-prep", methods=["POST"])
@jwt_required()
def interview_prep():
    data = request.get_json(silent=True) or {}
    job_role = (data.get("job_role") or "Software Developer").strip()
    domain = (data.get("domain") or "All").strip()
    difficulty = (data.get("difficulty") or "all").strip()
    count = data.get("count", 6)
    result = generate_interview_questions(
        job_role=job_role,
        domain=domain,
        difficulty=difficulty,
        count=count,
    )
    return jsonify(result), 200


@ai_bp.route("/predict/metrics", methods=["GET"])
@jwt_required()
def prediction_metrics():
    res = train_and_evaluate()
    res.pop("pipeline", None)
    return jsonify(res), 200


@ai_bp.route("/predict", methods=["POST"])
@jwt_required()
def predict():
    data = request.get_json(silent=True) or {}
    user = get_current_user()

    # If no explicit features supplied and caller is a student, populate from their DB profile
    if not data and user and user.student:
        s = user.student
        features = {
            "cgpa": s.cgpa,
            "active_backlogs": s.active_backlogs,
            "skills_count": len(s.skills),
            "projects_count": len(s.projects),
            "certifications_count": len(s.certifications),
            "internship_count": s.internship_count,
            "internship_months": s.internship_months,
            "branch": s.branch,
        }
    else:
        s = user.student if user and user.role == "student" else None
        features = {
            "cgpa": data.get("cgpa", s.cgpa if s else 7.5),
            "active_backlogs": data.get("active_backlogs", s.active_backlogs if s else 0),
            "skills_count": data.get("skills_count", len(s.skills) if s else 5),
            "projects_count": data.get("projects_count", len(s.projects) if s else 2),
            "certifications_count": data.get("certifications_count", len(s.certifications) if s else 1),
            "internship_count": data.get("internship_count", s.internship_count if s else 0),
            "internship_months": data.get("internship_months", s.internship_months if s else 0),
            "branch": data.get("branch", s.branch if s else "CSE"),
        }

    result = predict_placement(features)
    return jsonify(result), 200
