import csv
import io
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from flask import Blueprint, Response, jsonify, request
from flask_jwt_extended import jwt_required
from app.extensions import db
from app.models import TestCase, TestExecution
from app.services.security import get_current_user, role_required
from app.utils.validators import VALID_TEST_PRIORITIES, VALID_TEST_STATUSES

qa_bp = Blueprint("qa", __name__, url_prefix="/api/qa")


@qa_bp.route("/summary", methods=["GET"])
@jwt_required()
def qa_summary():
    cases = TestCase.query.all()
    total = len(cases)
    counts = {"pass": 0, "fail": 0, "blocked": 0, "not_run": 0}
    by_module: dict[str, dict] = {}
    for tc in cases:
        st = tc.status if tc.status in counts else "not_run"
        counts[st] += 1
        m = by_module.setdefault(tc.module, {"module": tc.module, "total": 0, "pass": 0, "fail": 0, "blocked": 0, "not_run": 0})
        m["total"] += 1
        m[st] += 1

    executed = counts["pass"] + counts["fail"] + counts["blocked"]
    pass_pct = round((counts["pass"] / executed) * 100.0, 1) if executed else 0.0
    overall_pass_pct = round((counts["pass"] / total) * 100.0, 1) if total else 0.0

    recent_executions = (
        TestExecution.query.order_by(TestExecution.executed_at.desc()).limit(15).all()
    )
    return jsonify(
        {
            "summary": {
                "total_tests": total,
                "executed_tests": executed,
                "passed": counts["pass"],
                "failed": counts["fail"],
                "blocked": counts["blocked"],
                "not_run": counts["not_run"],
                "pass_percentage_of_executed": pass_pct,
                "pass_percentage_overall": overall_pass_pct,
            },
            "by_module": sorted(by_module.values(), key=lambda x: x["module"]),
            "recent_executions": [e.to_dict() for e in recent_executions],
        }
    ), 200


@qa_bp.route("/test-cases", methods=["GET"])
@jwt_required()
def list_test_cases():
    module = (request.args.get("module") or "").strip().lower()
    status = (request.args.get("status") or "").strip().lower()
    priority = (request.args.get("priority") or "").strip().lower()
    search = (request.args.get("search") or "").strip().lower()

    cases = TestCase.query.order_by(TestCase.case_code.asc()).all()
    if module and module != "all":
        cases = [c for c in cases if (c.module or "").lower() == module]
    if status and status != "all":
        cases = [c for c in cases if (c.status or "").lower() == status]
    if priority and priority != "all":
        cases = [c for c in cases if (c.priority or "").lower() == priority]
    if search:
        cases = [
            c
            for c in cases
            if search in (c.case_code or "").lower()
            or search in (c.scenario or "").lower()
            or search in (c.module or "").lower()
        ]
    return jsonify(
        {
            "test_cases": [c.to_dict(include_history=False) for c in cases],
            "total": len(cases),
        }
    ), 200


@qa_bp.route("/test-cases", methods=["POST"])
@role_required("officer")
def create_test_case():
    data = request.get_json(silent=True) or {}
    module = (data.get("module") or "").strip()
    scenario = (data.get("scenario") or "").strip()
    test_steps = (data.get("test_steps") or "").strip()
    expected_result = (data.get("expected_result") or "").strip()
    if not module or not scenario or not test_steps or not expected_result:
        return jsonify({"error": "module, scenario, test_steps, and expected_result are required."}), 400

    priority = (data.get("priority") or "medium").strip().lower()
    if priority not in VALID_TEST_PRIORITIES:
        priority = "medium"

    case_code = (data.get("case_code") or "").strip().upper()
    if not case_code:
        existing_count = TestCase.query.count() + 1
        case_code = f"TC-{existing_count:03d}"
        while TestCase.query.filter_by(case_code=case_code).first():
            existing_count += 1
            case_code = f"TC-{existing_count:03d}"

    if TestCase.query.filter_by(case_code=case_code).first():
        return jsonify({"error": f"Test case code '{case_code}' already exists."}), 409

    user = get_current_user()
    # Never mark newly created unexecuted test cases as passed
    tc = TestCase(
        case_code=case_code,
        module=module,
        scenario=scenario,
        preconditions=(data.get("preconditions") or "").strip() or None,
        test_steps=test_steps,
        expected_result=expected_result,
        priority=priority,
        status="not_run",
        automated=bool(data.get("automated", False)),
        created_by=user.id if user else None,
    )
    db.session.add(tc)
    db.session.commit()
    return jsonify({"message": "Test case created.", "test_case": tc.to_dict(include_history=True)}), 201


@qa_bp.route("/test-cases/<int:case_id>", methods=["PUT", "PATCH"])
@role_required("officer")
def update_test_case(case_id: int):
    tc = TestCase.query.get(case_id)
    if not tc:
        return jsonify({"error": "Test case not found."}), 404
    data = request.get_json(silent=True) or {}
    for field in ("module", "scenario", "preconditions", "test_steps", "expected_result", "actual_result"):
        if field in data:
            setattr(tc, field, (data.get(field) or "").strip() or (None if field in ("preconditions", "actual_result") else getattr(tc, field)))
    if "priority" in data and data["priority"].lower() in VALID_TEST_PRIORITIES:
        tc.priority = data["priority"].lower()
    if "status" in data and data["status"].lower() in VALID_TEST_STATUSES:
        tc.status = data["status"].lower()
    if "automated" in data:
        tc.automated = bool(data["automated"])
    db.session.commit()
    return jsonify({"message": "Test case updated.", "test_case": tc.to_dict(include_history=True)}), 200


@qa_bp.route("/test-cases/<int:case_id>/execute", methods=["POST"])
@role_required("officer")
def execute_test_case(case_id: int):
    tc = TestCase.query.get(case_id)
    if not tc:
        return jsonify({"error": "Test case not found."}), 404
    data = request.get_json(silent=True) or {}
    status = (data.get("status") or "").strip().lower()
    if status not in VALID_TEST_STATUSES:
        return jsonify({"error": f"Invalid status. Allowed: {', '.join(sorted(VALID_TEST_STATUSES))}"}), 400
    actual_result = (data.get("actual_result") or "").strip()
    if not actual_result:
        return jsonify({"error": "actual_result is required when logging a test execution."}), 400

    user = get_current_user()
    execution = TestExecution(
        test_case_id=tc.id,
        status=status,
        actual_result=actual_result,
        executed_by=user.id if user else None,
        execution_type=(data.get("execution_type") or "manual").strip().lower(),
        duration_ms=int(data["duration_ms"]) if str(data.get("duration_ms", "")).isdigit() else None,
    )
    tc.status = status
    tc.actual_result = actual_result
    db.session.add(execution)
    db.session.commit()
    return jsonify(
        {
            "message": f"Execution logged ({status}).",
            "execution": execution.to_dict(),
            "test_case": tc.to_dict(include_history=True),
        }
    ), 201


@qa_bp.route("/run-automated", methods=["POST"])
@role_required("officer")
def run_automated_suite():
    """Actually execute the backend pytest suite and return real parsed results."""
    backend_dir = Path(__file__).resolve().parents[2]
    tests_dir = backend_dir / "app" / "tests"
    if not tests_dir.exists():
        return jsonify({"error": "Automated test directory not found."}), 404

    start = time.time()
    try:
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", str(tests_dir), "-q", "--tb=short"],
            cwd=str(backend_dir),
            capture_output=True,
            text=True,
            timeout=90,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        )
    except subprocess.TimeoutExpired:
        return jsonify({"error": "Pytest execution timed out after 90 seconds."}), 504

    duration_ms = int((time.time() - start) * 1000)
    output = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")

    passed = failed = skipped = errors = 0
    m_pass = re.search(r"(\d+)\s+passed", output)
    m_fail = re.search(r"(\d+)\s+failed", output)
    m_skip = re.search(r"(\d+)\s+skipped", output)
    m_err = re.search(r"(\d+)\s+error", output)
    if m_pass:
        passed = int(m_pass.group(1))
    if m_fail:
        failed = int(m_fail.group(1))
    if m_skip:
        skipped = int(m_skip.group(1))
    if m_err:
        errors = int(m_err.group(1))

    return jsonify(
        {
            "exit_code": proc.returncode,
            "duration_ms": duration_ms,
            "results": {
                "passed": passed,
                "failed": failed,
                "skipped": skipped,
                "errors": errors,
                "total": passed + failed + skipped + errors,
            },
            "status": "pass" if proc.returncode == 0 else "fail",
            "output": output.strip()[-4000:],
        }
    ), 200


@qa_bp.route("/export/csv", methods=["GET"])
@role_required("officer")
def export_qa_csv():
    cases = TestCase.query.order_by(TestCase.case_code.asc()).all()
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        ["Test Case ID", "Module", "Scenario", "Priority", "Status", "Automated", "Expected Result", "Actual Result"]
    )
    for tc in cases:
        writer.writerow(
            [tc.case_code, tc.module, tc.scenario, tc.priority, tc.status, "Yes" if tc.automated else "No", tc.expected_result, tc.actual_result or ""]
        )
    return Response(
        buf.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": 'attachment; filename="placementor_qa_report.csv"'},
    )
