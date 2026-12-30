from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db


def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(191), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="student", index=True)
    full_name = db.Column(db.String(150), nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    student = db.relationship("Student", back_populates="user", uselist=False, cascade="all, delete-orphan")
    officer = db.relationship("PlacementOfficer", back_populates="user", uselist=False, cascade="all, delete-orphan")
    reset_tokens = db.relationship("PasswordResetToken", back_populates="user", cascade="all, delete-orphan")

    def set_password(self, password: str) -> None:
        from flask import current_app, has_app_context
        method = (
            current_app.config.get("PASSWORD_HASH_METHOD", "pbkdf2:sha256:600000")
            if has_app_context()
            else "pbkdf2:sha256:600000"
        )
        self.password_hash = generate_password_hash(password, method=method)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def to_dict(self, include_profile: bool = False) -> dict:
        data = {
            "id": self.id,
            "email": self.email,
            "role": self.role,
            "full_name": self.full_name,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_profile:
            if self.role == "student" and self.student:
                data["profile"] = self.student.to_dict(include_details=True)
            elif self.role == "officer" and self.officer:
                data["profile"] = self.officer.to_dict()
        return data


class PasswordResetToken(db.Model):
    __tablename__ = "password_reset_tokens"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    token_hash = db.Column(db.String(128), unique=True, nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    used_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    user = db.relationship("User", back_populates="reset_tokens")


class PlacementOfficer(db.Model):
    __tablename__ = "placement_officers"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    employee_id = db.Column(db.String(50), unique=True, nullable=False)
    department = db.Column(db.String(100), nullable=False, default="Training & Placement Cell")
    designation = db.Column(db.String(100), nullable=False, default="Placement Officer")
    phone = db.Column(db.String(25), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    user = db.relationship("User", back_populates="officer")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "employee_id": self.employee_id,
            "department": self.department,
            "designation": self.designation,
            "phone": self.phone,
            "full_name": self.user.full_name if self.user else None,
            "email": self.user.email if self.user else None,
        }


class Student(db.Model):
    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    roll_number = db.Column(db.String(50), unique=True, nullable=False)
    phone = db.Column(db.String(25), nullable=True)
    college_name = db.Column(db.String(180), nullable=False, default="PlaceMentor Institute of Technology")
    branch = db.Column(db.String(50), nullable=False, index=True)
    graduation_year = db.Column(db.Integer, nullable=False, index=True)
    cgpa = db.Column(db.Float, nullable=False, default=0.0, index=True)
    active_backlogs = db.Column(db.Integer, nullable=False, default=0)
    internship_count = db.Column(db.Integer, nullable=False, default=0)
    internship_months = db.Column(db.Integer, nullable=False, default=0)
    tenth_percentage = db.Column(db.Float, nullable=True)
    twelfth_percentage = db.Column(db.Float, nullable=True)
    bio = db.Column(db.Text, nullable=True)
    linkedin_url = db.Column(db.String(255), nullable=True)
    github_url = db.Column(db.String(255), nullable=True)
    portfolio_url = db.Column(db.String(255), nullable=True)
    placement_status = db.Column(db.String(20), nullable=False, default="unplaced", index=True)
    placed_package_lpa = db.Column(db.Float, nullable=True)
    placed_company_name = db.Column(db.String(150), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    user = db.relationship("User", back_populates="student")
    skills = db.relationship("StudentSkill", back_populates="student", cascade="all, delete-orphan")
    certifications = db.relationship("Certification", back_populates="student", cascade="all, delete-orphan")
    projects = db.relationship("Project", back_populates="student", cascade="all, delete-orphan")
    resumes = db.relationship("ResumeRecord", back_populates="student", cascade="all, delete-orphan")
    applications = db.relationship("Application", back_populates="student", cascade="all, delete-orphan")
    recommendations = db.relationship("AIRecommendation", back_populates="student", cascade="all, delete-orphan")
    skill_gap_reports = db.relationship("SkillGapReport", back_populates="student", cascade="all, delete-orphan")

    def skill_names(self) -> list[str]:
        return [s.skill_name for s in self.skills]

    def active_resume(self):
        active = [r for r in self.resumes if r.is_active]
        return sorted(active, key=lambda r: r.uploaded_at or utcnow(), reverse=True)[0] if active else None

    def to_dict(self, include_details: bool = False) -> dict:
        data = {
            "id": self.id,
            "user_id": self.user_id,
            "full_name": self.user.full_name if self.user else None,
            "email": self.user.email if self.user else None,
            "roll_number": self.roll_number,
            "phone": self.phone,
            "college_name": self.college_name,
            "branch": self.branch,
            "graduation_year": self.graduation_year,
            "cgpa": round(float(self.cgpa or 0), 2),
            "active_backlogs": int(self.active_backlogs or 0),
            "internship_count": int(self.internship_count or 0),
            "internship_months": int(self.internship_months or 0),
            "tenth_percentage": float(self.tenth_percentage) if self.tenth_percentage is not None else None,
            "twelfth_percentage": float(self.twelfth_percentage) if self.twelfth_percentage is not None else None,
            "bio": self.bio,
            "linkedin_url": self.linkedin_url,
            "github_url": self.github_url,
            "portfolio_url": self.portfolio_url,
            "placement_status": self.placement_status,
            "placed_package_lpa": float(self.placed_package_lpa) if self.placed_package_lpa is not None else None,
            "placed_company_name": self.placed_company_name,
            "skills_count": len(self.skills),
            "certifications_count": len(self.certifications),
            "projects_count": len(self.projects),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_details:
            data["skills"] = [s.to_dict() for s in self.skills]
            data["certifications"] = [c.to_dict() for c in self.certifications]
            data["projects"] = [p.to_dict() for p in self.projects]
            resume = self.active_resume()
            data["active_resume"] = resume.to_dict(include_analysis=False) if resume else None
        return data
