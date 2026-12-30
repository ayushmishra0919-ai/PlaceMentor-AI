"""AI Placement Assistant Chatbot.

Uses actual database context for factual answers. Calls an external LLM API ONLY
when explicitly configured via environment variables (OPENAI_API_KEY or
GEMINI_API_KEY). Otherwise transparently uses a structured local fallback.
"""

from __future__ import annotations

import requests
from flask import current_app
from app.config import get_llm_status
from app.models import Application, PlacementDrive
from app.services.eligibility import evaluate_student_for_drive


def _build_student_context(student) -> tuple[str, dict]:
    if not student:
        open_drives = PlacementDrive.query.filter_by(status="open").all()
        summary = f"There are currently {len(open_drives)} open placement drives on PlaceMentor AI."
        return summary, {"open_drives": open_drives, "eligible": [], "ineligible": [], "applications": []}

    open_drives = PlacementDrive.query.filter_by(status="open").all()
    eligible = []
    ineligible = []
    for drv in open_drives:
        res = evaluate_student_for_drive(student, drv)
        entry = {
            "id": drv.id,
            "company": drv.company.name if drv.company else "Company",
            "title": drv.job_title,
            "package_lpa": float(drv.package_lpa),
            "deadline": drv.application_deadline.isoformat() if drv.application_deadline else "",
            "missing_skills": res["missing_skills"],
            "reasons": res["reasons"],
        }
        if res["eligible"]:
            eligible.append(entry)
        else:
            ineligible.append(entry)

    apps = Application.query.filter_by(student_id=student.id).all()
    app_lines = [
        f"{a.drive.company.name if a.drive and a.drive.company else 'Company'} - "
        f"{a.drive.job_title if a.drive else 'Role'}: {a.status}"
        for a in apps
    ]

    context_text = (
        f"Student Profile (non-confidential summary):\n"
        f"- Branch: {student.branch}, Graduation Year: {student.graduation_year}, CGPA: {student.cgpa:.2f}, "
        f"Active Backlogs: {student.active_backlogs}\n"
        f"- Skills: {', '.join(student.skill_names()) or 'None listed'}\n"
        f"- Placement Status: {student.placement_status}\n"
        f"- Eligible Open Drives ({len(eligible)}): "
        + ("; ".join(f"{e['company']} ({e['title']}, {e['package_lpa']} LPA)" for e in eligible) or "None")
        + f"\n- Not Eligible Open Drives ({len(ineligible)}): "
        + ("; ".join(f"{i['company']} ({i['title']})" for i in ineligible) or "None")
        + f"\n- Applications ({len(apps)}): "
        + ("; ".join(app_lines) or "No applications yet")
    )

    return context_text, {
        "open_drives": open_drives,
        "eligible": eligible,
        "ineligible": ineligible,
        "applications": apps,
    }


def _call_openai(message: str, context_text: str) -> str | None:
    api_key = current_app.config.get("OPENAI_API_KEY")
    model = current_app.config.get("OPENAI_MODEL", "gpt-4o-mini")
    if not api_key:
        return None
    try:
        resp = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "model": model,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are PlaceMentor AI, a helpful college placement advisor. "
                            "Base factual answers strictly on the provided platform context. "
                            "Never fabricate drives, eligibility, or guarantees."
                        ),
                    },
                    {"role": "system", "content": context_text},
                    {"role": "user", "content": message},
                ],
                "temperature": 0.4,
                "max_tokens": 500,
            },
            timeout=15,
        )
        if resp.status_code == 200:
            return resp.json()["choices"][0]["message"]["content"].strip()
    except requests.RequestException:
        return None
    return None


def _call_gemini(message: str, context_text: str) -> str | None:
    api_key = current_app.config.get("GEMINI_API_KEY")
    model = current_app.config.get("GEMINI_MODEL", "gemini-2.0-flash")
    if not api_key:
        return None
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        prompt = (
            "You are PlaceMentor AI, a college placement advisor. Use only the factual context below "
            "for student-specific claims.\n\n"
            f"CONTEXT:\n{context_text}\n\nUSER QUESTION:\n{message}"
        )
        resp = requests.post(
            url,
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=15,
        )
        if resp.status_code == 200:
            data = resp.json()
            return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except (requests.RequestException, KeyError, IndexError):
        return None
    return None


def _local_fallback_answer(message: str, student, data: dict) -> str:
    q = (message or "").lower()
    eligible = data["eligible"]
    ineligible = data["ineligible"]
    apps = data["applications"]

    if any(k in q for k in ["eligible", "eligibility", "qualify", "criteria"]):
        if not student:
            return f"Currently there are {len(data['open_drives'])} open placement drives. Log in as a student to check personalized eligibility."
        lines = [f"Based on your live database profile (CGPA {student.cgpa:.2f}, {student.active_backlogs} backlogs, branch {student.branch}):"]
        if eligible:
            lines.append(f"\nEligible open drives ({len(eligible)}):")
            for e in eligible[:6]:
                lines.append(f"• {e['company']} — {e['title']} ({e['package_lpa']} LPA, deadline {e['deadline']})")
        else:
            lines.append("\nYou are not currently eligible for any open drives.")
        if ineligible:
            lines.append(f"\nNot eligible ({len(ineligible)}) — top reasons:")
            for i in ineligible[:4]:
                reason = i["reasons"][0] if i["reasons"] else "Criteria not met"
                lines.append(f"• {i['company']} — {i['title']}: {reason}")
        return "\n".join(lines)

    if any(k in q for k in ["drive", "job", "opening", "company", "companies", "available"]):
        open_drives = data["open_drives"]
        if not open_drives:
            return "There are currently no open placement drives in the database."
        lines = [f"Here are the currently open placement drives ({len(open_drives)}):"]
        for d in open_drives[:8]:
            comp = d.company.name if d.company else "Company"
            lines.append(f"• {comp} — {d.job_title} | {d.package_lpa} LPA | Min CGPA {d.min_cgpa} | Skills: {d.required_skills}")
        return "\n".join(lines)

    if any(k in q for k in ["application", "status", "applied", "track", "round", "shortlist"]):
        if not student:
            return "Application status tracking is available on your Student Dashboard once signed in."
        if not apps:
            return "You have not submitted any placement applications yet. Visit Placement Drives or Job Recommendations to apply."
        lines = [f"Your current applications ({len(apps)}):"]
        for a in apps:
            comp = a.drive.company.name if a.drive and a.drive.company else "Company"
            title = a.drive.job_title if a.drive else "Role"
            rounds_info = f" ({len(a.rounds)} round(s) logged)" if a.rounds else ""
            lines.append(f"• {comp} — {title}: **{a.status.upper()}**{rounds_info}")
        return "\n".join(lines)

    if any(k in q for k in ["resume", "cv", "ats"]):
        if student and student.active_resume() and student.active_resume().analysis_json:
            analysis = student.active_resume().analysis_json
            score = analysis.get("resume_quality_score", "N/A")
            tips = analysis.get("suggested_improvements", [])[:3]
            tip_text = "\n".join(f"• {t}" for t in tips) if tips else "• Keep your resume updated with recent projects."
            return f"Your active resume scored {score}/100 in the NLP analyzer.\nTop improvements:\n{tip_text}"
        return (
            "To improve your fresher resume:\n"
            "• Keep it to 1 clean, text-based page (PDF/DOCX, not scanned image).\n"
            "• Highlight 2-3 projects with tech stack, metrics, and GitHub links.\n"
            "• Match keywords to the job's required skills.\n"
            "• Upload it in the Resume Analyzer tab for detailed NLP feedback."
        )

    if any(k in q for k in ["skill", "gap", "learn", "improve"]):
        if student and ineligible:
            missing_set = []
            for item in ineligible:
                for ms in item["missing_skills"]:
                    if ms not in missing_set:
                        missing_set.append(ms)
            if missing_set:
                return (
                    "Across open drives you aren't yet eligible for, these required skills are missing from your profile:\n"
                    f"• {', '.join(missing_set[:8])}\n\n"
                    "Open the Skill Gap Analysis tab to generate a prioritized learning roadmap."
                )
        return (
            "For strong fresher placement readiness, prioritize:\n"
            "• Programming & Core CS: Python/Java, OOP, DSA, DBMS & SQL\n"
            "• Role-specific depth: Flask/React (Dev), Pandas/NumPy/Power BI (Data), Pytest/API Testing (QA)\n"
            "• Engineering habits: Git, GitHub portfolio, testing, and clear communication."
        )

    if any(k in q for k in ["interview", "prepare", "prep", "question", "hr", "technical"]):
        return (
            "Effective placement interview preparation strategy:\n"
            "1. Master your resume projects — explain architecture, trade-offs, and your exact contribution.\n"
            "2. Revise SQL JOINs, indexing, OOP pillars, Python basics, and core DSA patterns.\n"
            "3. Prepare STAR-method answers for HR questions (strengths, teamwork, challenge, why this role).\n"
            "4. Use the Interview Prep tab to practice domain- and difficulty-filtered Q&A with model answers."
        )

    if student:
        return (
            f"I can help with your placement journey! Right now you have **{len(eligible)} eligible open drive(s)** "
            f"and **{len(apps)} active application(s)**.\n\nTry asking:\n"
            "• Which drives am I eligible for?\n"
            "• What is my application status?\n"
            "• What skills am I missing?\n"
            "• How can I improve my resume?\n"
            "• How should I prepare for interviews?"
        )
    return (
        "Welcome to PlaceMentor AI! I can answer questions about open placement drives, eligibility rules, "
        "resume tips, required skills, and interview preparation. Sign in as a student for personalized answers."
    )


def answer_placement_question(message: str, student=None) -> dict:
    """Respond using configured LLM API or transparent local DB-backed fallback."""
    context_text, data = _build_student_context(student)
    llm_info = get_llm_status(current_app.config)
    reply = None
    mode = "local_fallback"
    provider = "local_knowledge_and_db_retrieval"

    if llm_info["configured"]:
        if llm_info["provider"] == "openai":
            reply = _call_openai(message, context_text)
            if reply:
                mode = "llm_api"
                provider = f"openai ({llm_info['model']})"
        elif llm_info["provider"] == "gemini":
            reply = _call_gemini(message, context_text)
            if reply:
                mode = "llm_api"
                provider = f"gemini ({llm_info['model']})"

    if not reply:
        reply = _local_fallback_answer(message, student, data)

    note = (
        f"Powered by live LLM API: {provider}."
        if mode == "llm_api"
        else "No external LLM API key is configured. Responding via local PlaceMentor knowledge & live database retrieval."
    )

    return {
        "reply": reply,
        "mode": mode,
        "provider": provider,
        "disclosure": note,
        "stats_used": {
            "open_drives": len(data["open_drives"]),
            "eligible_drives": len(data["eligible"]),
            "applications": len(data["applications"]),
        },
    }
