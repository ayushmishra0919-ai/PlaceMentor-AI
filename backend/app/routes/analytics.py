from flask import Blueprint, Response, jsonify, request
from flask_jwt_extended import jwt_required
from app.analytics.metrics import compute_analytics, generate_placement_csv
from app.services.security import role_required

analytics_bp = Blueprint("analytics", __name__, url_prefix="/api/analytics")


def _extract_filters():
    return {
        "academic_year": request.args.get("academic_year") or "",
        "branch": request.args.get("branch") or "",
        "company_id": request.args.get("company_id") or "",
        "placement_status": request.args.get("placement_status") or "",
    }


@analytics_bp.route("/overview", methods=["GET"])
@jwt_required()
def overview():
    filters = _extract_filters()
    data = compute_analytics(filters)
    return jsonify(data), 200


@analytics_bp.route("/branches", methods=["GET"])
@jwt_required()
def branch_analytics():
    data = compute_analytics(_extract_filters())
    return jsonify({"branch_analytics": data["branch_analytics"]}), 200


@analytics_bp.route("/companies", methods=["GET"])
@jwt_required()
def company_analytics():
    data = compute_analytics(_extract_filters())
    return jsonify({"company_analytics": data["company_analytics"]}), 200


@analytics_bp.route("/trends", methods=["GET"])
@jwt_required()
def placement_trends():
    data = compute_analytics(_extract_filters())
    return jsonify(
        {
            "monthly_trends": data["monthly_trends"],
            "cgpa_analysis": data["cgpa_analysis"],
            "conversion_funnel": data["conversion_funnel"],
        }
    ), 200


@analytics_bp.route("/export/csv", methods=["GET"])
@role_required("officer")
def export_csv():
    report_type = (request.args.get("report_type") or "students").strip().lower()
    if report_type not in ("students", "applications", "drives"):
        return jsonify({"error": "Invalid report_type. Choose students, applications, or drives."}), 400
    csv_text, filename = generate_placement_csv(_extract_filters(), report_type=report_type)
    return Response(
        csv_text,
        mimetype="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
