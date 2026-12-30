from app.extensions import db
from .user import utcnow


class AIRecommendation(db.Model):
    __tablename__ = "ai_recommendations"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    drive_id = db.Column(db.Integer, db.ForeignKey("placement_drives.id", ondelete="CASCADE"), nullable=False, index=True)
    similarity_score = db.Column(db.Float, nullable=False)
    matching_skills = db.Column(db.Text, nullable=True)
    missing_skills = db.Column(db.Text, nullable=True)
    eligibility_status = db.Column(db.String(20), nullable=False)
    explanation = db.Column(db.Text, nullable=False)
    generated_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    student = db.relationship("Student", back_populates="recommendations")
    drive = db.relationship("PlacementDrive")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "student_id": self.student_id,
            "drive_id": self.drive_id,
            "job_title": self.drive.job_title if self.drive else None,
            "company_name": self.drive.company.name if self.drive and self.drive.company else None,
            "similarity_score": round(float(self.similarity_score), 2),
            "matching_skills": [s for s in (self.matching_skills or "").split(",") if s],
            "missing_skills": [s for s in (self.missing_skills or "").split(",") if s],
            "eligibility_status": self.eligibility_status,
            "explanation": self.explanation,
            "generated_at": self.generated_at.isoformat() if self.generated_at else None,
        }


class SkillGapReport(db.Model):
    __tablename__ = "skill_gap_reports"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    drive_id = db.Column(db.Integer, db.ForeignKey("placement_drives.id", ondelete="SET NULL"), nullable=True, index=True)
    target_role = db.Column(db.String(160), nullable=False)
    matched_skills = db.Column(db.Text, nullable=True)
    missing_skills = db.Column(db.Text, nullable=True)
    skills_to_improve = db.Column(db.Text, nullable=True)
    learning_priorities_json = db.Column(db.JSON, nullable=True)
    readiness_score = db.Column(db.Float, nullable=False, default=0.0)
    summary = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    student = db.relationship("Student", back_populates="skill_gap_reports")
    drive = db.relationship("PlacementDrive")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "student_id": self.student_id,
            "drive_id": self.drive_id,
            "target_role": self.target_role,
            "matched_skills": [s for s in (self.matched_skills or "").split(",") if s],
            "missing_skills": [s for s in (self.missing_skills or "").split(",") if s],
            "skills_to_improve": [s for s in (self.skills_to_improve or "").split(",") if s],
            "learning_priorities": self.learning_priorities_json or [],
            "readiness_score": round(float(self.readiness_score), 2),
            "summary": self.summary,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
