import re
from datetime import date, datetime
from typing import Optional

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
URL_RE = re.compile(r"^https?://[^\s/$.?#].[^\s]*$", re.IGNORECASE)

VALID_BRANCHES = {"CSE", "IT", "ECE", "EE", "ME", "CE", "DS", "AI", "AIDS", "AIML"}
VALID_APPLICATION_STATUSES = {
    "applied",
    "shortlisted",
    "interviewing",
    "offered",
    "selected",
    "rejected",
    "withdrawn",
}
VALID_ROUND_STATUSES = {"scheduled", "passed", "failed", "pending", "skipped"}
VALID_TEST_STATUSES = {"pass", "fail", "blocked", "not_run"}
VALID_TEST_PRIORITIES = {"critical", "high", "medium", "low"}


def is_valid_email(email: str) -> bool:
    return bool(email and EMAIL_RE.match(email.strip()))


def is_valid_url(url: str) -> bool:
    if not url:
        return True
    return bool(URL_RE.match(url.strip()))


def validate_password(password: str) -> tuple[bool, str]:
    if not password or len(password) < 8:
        return False, "Password must be at least 8 characters long."
    if not re.search(r"[A-Za-z]", password):
        return False, "Password must contain at least one letter."
    if not re.search(r"\d", password):
        return False, "Password must contain at least one digit."
    return True, ""


def parse_iso_date(value: Optional[str]) -> Optional[date]:
    if not value:
        return None
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    text = str(value).strip()
    if "T" in text:
        text = text.split("T", 1)[0]
    return datetime.strptime(text, "%Y-%m-%d").date()


def parse_iso_datetime(value: Optional[str]) -> Optional[datetime]:
    if not value:
        return None
    if isinstance(value, datetime):
        return value
    text = str(value).strip().replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(text)
        return dt.replace(tzinfo=None)
    except ValueError:
        return datetime.strptime(text[:10], "%Y-%m-%d")


def normalize_skill(skill: str) -> str:
    return re.sub(r"\s+", " ", (skill or "").strip())


def parse_list_field(value) -> list[str]:
    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]
    if isinstance(value, str):
        return [v.strip() for v in value.split(",") if v.strip()]
    return []
