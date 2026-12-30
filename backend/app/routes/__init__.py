from .auth import auth_bp
from .students import students_bp
from .companies import companies_bp
from .drives import drives_bp
from .applications import applications_bp
from .ai import ai_bp
from .analytics import analytics_bp
from .qa import qa_bp

ALL_BLUEPRINTS = [
    auth_bp,
    students_bp,
    companies_bp,
    drives_bp,
    applications_bp,
    ai_bp,
    analytics_bp,
    qa_bp,
]
