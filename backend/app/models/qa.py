from app.extensions import db
from .user import utcnow


class TestCase(db.Model):
    __tablename__ = "test_cases"

    id = db.Column(db.Integer, primary_key=True)
    case_code = db.Column(db.String(30), unique=True, nullable=False)
    module = db.Column(db.String(80), nullable=False, index=True)
    scenario = db.Column(db.String(255), nullable=False)
    preconditions = db.Column(db.Text, nullable=True)
    test_steps = db.Column(db.Text, nullable=False)
    expected_result = db.Column(db.Text, nullable=False)
    priority = db.Column(db.String(20), nullable=False, default="medium", index=True)
    status = db.Column(db.String(20), nullable=False, default="not_run", index=True)
    actual_result = db.Column(db.Text, nullable=True)
    automated = db.Column(db.Boolean, nullable=False, default=False)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    executions = db.relationship(
        "TestExecution",
        back_populates="test_case",
        order_by="desc(TestExecution.executed_at)",
        cascade="all, delete-orphan",
    )

    def to_dict(self, include_history: bool = False) -> dict:
        data = {
            "id": self.id,
            "case_code": self.case_code,
            "module": self.module,
            "scenario": self.scenario,
            "preconditions": self.preconditions,
            "test_steps": self.test_steps,
            "expected_result": self.expected_result,
            "priority": self.priority,
            "status": self.status,
            "actual_result": self.actual_result,
            "automated": self.automated,
            "execution_count": len(self.executions),
            "last_executed_at": (
                self.executions[0].executed_at.isoformat() if self.executions else None
            ),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_history:
            data["executions"] = [e.to_dict() for e in self.executions[:10]]
        return data


class TestExecution(db.Model):
    __tablename__ = "test_executions"

    id = db.Column(db.Integer, primary_key=True)
    test_case_id = db.Column(db.Integer, db.ForeignKey("test_cases.id", ondelete="CASCADE"), nullable=False, index=True)
    status = db.Column(db.String(20), nullable=False, index=True)
    actual_result = db.Column(db.Text, nullable=False)
    executed_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    execution_type = db.Column(db.String(20), nullable=False, default="manual")
    duration_ms = db.Column(db.Integer, nullable=True)
    executed_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    test_case = db.relationship("TestCase", back_populates="executions")
    executor = db.relationship("User")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "test_case_id": self.test_case_id,
            "case_code": self.test_case.case_code if self.test_case else None,
            "scenario": self.test_case.scenario if self.test_case else None,
            "module": self.test_case.module if self.test_case else None,
            "status": self.status,
            "actual_result": self.actual_result,
            "executed_by_name": self.executor.full_name if self.executor else "System",
            "execution_type": self.execution_type,
            "duration_ms": self.duration_ms,
            "executed_at": self.executed_at.isoformat() if self.executed_at else None,
        }
