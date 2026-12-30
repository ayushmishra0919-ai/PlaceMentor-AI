from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from app.extensions import db
from app.models import Company
from app.services.security import get_current_user, role_required
from app.utils.validators import is_valid_email, is_valid_url

companies_bp = Blueprint("companies", __name__, url_prefix="/api/companies")


@companies_bp.route("", methods=["GET"])
@jwt_required()
def list_companies():
    search = (request.args.get("search") or "").strip().lower()
    industry = (request.args.get("industry") or "").strip().lower()
    companies = Company.query.order_by(Company.name.asc()).all()
    if search:
        companies = [
            c
            for c in companies
            if search in (c.name or "").lower()
            or search in (c.industry or "").lower()
            or search in (c.location or "").lower()
        ]
    if industry and industry != "all":
        companies = [c for c in companies if (c.industry or "").lower() == industry]
    return jsonify(
        {
            "companies": [c.to_dict(include_stats=True) for c in companies],
            "total": len(companies),
        }
    ), 200


@companies_bp.route("/<int:company_id>", methods=["GET"])
@jwt_required()
def get_company(company_id: int):
    company = Company.query.get(company_id)
    if not company:
        return jsonify({"error": "Company not found."}), 404
    return jsonify({"company": company.to_dict(include_stats=True)}), 200


@companies_bp.route("", methods=["POST"])
@role_required("officer")
def create_company():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    industry = (data.get("industry") or "").strip()
    if not name or not industry:
        return jsonify({"error": "Company name and industry are required."}), 400
    if Company.query.filter(db.func.lower(Company.name) == name.lower()).first():
        return jsonify({"error": "A company with this name already exists."}), 409
    website = (data.get("website") or "").strip() or None
    if website and not is_valid_url(website):
        return jsonify({"error": "Website must start with http:// or https://"}), 400
    hr_email = (data.get("hr_contact_email") or "").strip() or None
    if hr_email and not is_valid_email(hr_email):
        return jsonify({"error": "Invalid HR contact email."}), 400

    user = get_current_user()
    company = Company(
        name=name,
        industry=industry,
        website=website,
        location=(data.get("location") or "").strip() or None,
        description=(data.get("description") or "").strip() or None,
        hr_contact_name=(data.get("hr_contact_name") or "").strip() or None,
        hr_contact_email=hr_email,
        created_by=user.id if user else None,
    )
    db.session.add(company)
    db.session.commit()
    return jsonify({"message": "Company created successfully.", "company": company.to_dict(include_stats=True)}), 201


@companies_bp.route("/<int:company_id>", methods=["PUT", "PATCH"])
@role_required("officer")
def update_company(company_id: int):
    company = Company.query.get(company_id)
    if not company:
        return jsonify({"error": "Company not found."}), 404
    data = request.get_json(silent=True) or {}
    if "name" in data:
        new_name = (data.get("name") or "").strip()
        if not new_name:
            return jsonify({"error": "Company name cannot be empty."}), 400
        dup = Company.query.filter(
            db.func.lower(Company.name) == new_name.lower(), Company.id != company.id
        ).first()
        if dup:
            return jsonify({"error": "Another company with this name already exists."}), 409
        company.name = new_name
    if "industry" in data and str(data["industry"]).strip():
        company.industry = str(data["industry"]).strip()
    if "website" in data:
        val = (data.get("website") or "").strip() or None
        if val and not is_valid_url(val):
            return jsonify({"error": "Website must start with http:// or https://"}), 400
        company.website = val
    if "hr_contact_email" in data:
        val = (data.get("hr_contact_email") or "").strip() or None
        if val and not is_valid_email(val):
            return jsonify({"error": "Invalid HR contact email."}), 400
        company.hr_contact_email = val
    for field in ("location", "description", "hr_contact_name"):
        if field in data:
            setattr(company, field, (data.get(field) or "").strip() or None)
    db.session.commit()
    return jsonify({"message": "Company updated successfully.", "company": company.to_dict(include_stats=True)}), 200


@companies_bp.route("/<int:company_id>", methods=["DELETE"])
@role_required("officer")
def delete_company(company_id: int):
    company = Company.query.get(company_id)
    if not company:
        return jsonify({"error": "Company not found."}), 404
    db.session.delete(company)
    db.session.commit()
    return jsonify({"message": "Company deleted successfully."}), 200
