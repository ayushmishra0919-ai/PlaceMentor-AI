from app.extensions import db
from .user import utcnow


class Company(db.Model):
    __tablename__ = "companies"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(160), unique=True, nullable=False)
    industry = db.Column(db.String(100), nullable=False, index=True)
    website = db.Column(db.String(255), nullable=True)
    location = db.Column(db.String(150), nullable=True)
    description = db.Column(db.Text, nullable=True)
    hr_contact_name = db.Column(db.String(120), nullable=True)
    hr_contact_email = db.Column(db.String(191), nullable=True)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    drives = db.relationship("PlacementDrive", back_populates="company", cascade="all, delete-orphan")

    def to_dict(self, include_stats: bool = False) -> dict:
        data = {
            "id": self.id,
            "name": self.name,
            "industry": self.industry,
            "website": self.website,
            "location": self.location,
            "description": self.description,
            "hr_contact_name": self.hr_contact_name,
            "hr_contact_email": self.hr_contact_email,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_stats:
            data["drives_count"] = len(self.drives)
            data["open_drives_count"] = sum(1 for d in self.drives if d.status == "open")
        return data


class PlacementDrive(db.Model):
    __tablename__ = "placement_drives"

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    job_title = db.Column(db.String(160), nullable=False)
    job_type = db.Column(db.String(20), nullable=False, default="full_time")
    package_lpa = db.Column(db.Float, nullable=False)
    location = db.Column(db.String(150), nullable=False)
    academic_year = db.Column(db.String(20), nullable=False, index=True)
    min_cgpa = db.Column(db.Float, nullable=False, default=6.0)
    max_backlogs = db.Column(db.Integer, nullable=False, default=0)
    eligible_branches = db.Column(db.String(255), nullable=False)
    eligible_grad_years = db.Column(db.String(100), nullable=False)
    required_skills = db.Column(db.Text, nullable=False)
    job_description = db.Column(db.Text, nullable=False)
    application_deadline = db.Column(db.Date, nullable=False, index=True)
    drive_date = db.Column(db.Date, nullable=True)
    openings = db.Column(db.Integer, nullable=False, default=1)
    status = db.Column(db.String(20), nullable=False, default="open", index=True)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    company = db.relationship("Company", back_populates="drives")
    applications = db.relationship("Application", back_populates="drive", cascade="all, delete-orphan")

    def branch_list(self) -> list[str]:
        return [b.strip().upper() for b in (self.eligible_branches or "").split(",") if b.strip()]

    def grad_year_list(self) -> list[int]:
        years = []
        for y in (self.eligible_grad_years or "").split(","):
            y = y.strip()
            if y.isdigit():
                years.append(int(y))
        return years

    def skill_list(self) -> list[str]:
        return [s.strip() for s in (self.required_skills or "").split(",") if s.strip()]

    def to_dict(self, include_stats: bool = True) -> dict:
        data = {
            "id": self.id,
            "company_id": self.company_id,
            "company_name": self.company.name if self.company else None,
            "company_industry": self.company.industry if self.company else None,
            "job_title": self.job_title,
            "job_type": self.job_type,
            "package_lpa": float(self.package_lpa),
            "location": self.location,
            "academic_year": self.academic_year,
            "min_cgpa": float(self.min_cgpa),
            "max_backlogs": int(self.max_backlogs),
            "eligible_branches": self.branch_list(),
            "eligible_grad_years": self.grad_year_list(),
            "required_skills": self.skill_list(),
            "job_description": self.job_description,
            "application_deadline": self.application_deadline.isoformat() if self.application_deadline else None,
            "drive_date": self.drive_date.isoformat() if self.drive_date else None,
            "openings": int(self.openings),
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_stats:
            data["applications_count"] = len(self.applications)
            data["selected_count"] = sum(
                1 for a in self.applications if a.status in ("selected", "offered")
            )
        return data


class Application(db.Model):
    __tablename__ = "applications"
    __table_args__ = (
        db.UniqueConstraint("student_id", "drive_id", name="uq_student_drive"),
    )

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    drive_id = db.Column(db.Integer, db.ForeignKey("placement_drives.id", ondelete="CASCADE"), nullable=False, index=True)
    status = db.Column(db.String(20), nullable=False, default="applied", index=True)
    eligibility_status = db.Column(db.String(20), nullable=False, default="eligible")
    match_score = db.Column(db.Float, nullable=True)
    offered_package_lpa = db.Column(db.Float, nullable=True)
    remarks = db.Column(db.Text, nullable=True)
    applied_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    student = db.relationship("Student", back_populates="applications")
    drive = db.relationship("PlacementDrive", back_populates="applications")
    rounds = db.relationship(
        "RecruitmentRound",
        back_populates="application",
        order_by="RecruitmentRound.round_number",
        cascade="all, delete-orphan",
    )

    def to_dict(self, include_rounds: bool = True, include_student: bool = True) -> dict:
        data = {
            "id": self.id,
            "student_id": self.student_id,
            "drive_id": self.drive_id,
            "job_title": self.drive.job_title if self.drive else None,
            "company_id": self.drive.company_id if self.drive else None,
            "company_name": self.drive.company.name if self.drive and self.drive.company else None,
            "package_lpa": float(self.drive.package_lpa) if self.drive else None,
            "location": self.drive.location if self.drive else None,
            "academic_year": self.drive.academic_year if self.drive else None,
            "status": self.status,
            "eligibility_status": self.eligibility_status,
            "match_score": float(self.match_score) if self.match_score is not None else None,
            "offered_package_lpa": float(self.offered_package_lpa) if self.offered_package_lpa is not None else None,
            "remarks": self.remarks,
            "applied_at": self.applied_at.isoformat() if self.applied_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_student and self.student:
            data["student_name"] = self.student.user.full_name if self.student.user else None
            data["student_email"] = self.student.user.email if self.student.user else None
            data["student_roll"] = self.student.roll_number
            data["student_branch"] = self.student.branch
            data["student_cgpa"] = round(float(self.student.cgpa or 0), 2)
            data["student_backlogs"] = int(self.student.active_backlogs or 0)
        if include_rounds:
            data["rounds"] = [r.to_dict() for r in self.rounds]
        return data


class RecruitmentRound(db.Model):
    __tablename__ = "recruitment_rounds"

    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.Integer, db.ForeignKey("applications.id", ondelete="CASCADE"), nullable=False, index=True)
    round_number = db.Column(db.Integer, nullable=False)
    round_name = db.Column(db.String(120), nullable=False)
    scheduled_date = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(20), nullable=False, default="scheduled")
    feedback = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    application = db.relationship("Application", back_populates="rounds")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "application_id": self.application_id,
            "round_number": self.round_number,
            "round_name": self.round_name,
            "scheduled_date": self.scheduled_date.isoformat() if self.scheduled_date else None,
            "status": self.status,
            "feedback": self.feedback,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
