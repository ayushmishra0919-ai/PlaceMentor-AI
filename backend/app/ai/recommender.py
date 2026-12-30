"""AI Job Recommendation Engine using TF-IDF & Cosine Similarity."""

from __future__ import annotations

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from app.services.eligibility import canonical_skill, evaluate_student_for_drive


def _student_profile_text(student) -> str:
    parts = [student.branch or "", student.bio or ""]
    skills = student.skill_names()
    # Repeat skills gently to reflect core technical identity in TF-IDF space
    parts.extend(skills * 2)
    for proj in student.projects:
        parts.append(proj.title or "")
        parts.append(proj.tech_stack or "")
        parts.append(proj.description or "")
    for cert in student.certifications:
        parts.append(cert.title or "")
    resume = student.active_resume()
    if resume and resume.extracted_text:
        parts.append(resume.extracted_text[:2000])
    return " ".join(p for p in parts if p).strip()


def _drive_text(drive) -> str:
    parts = [
        drive.job_title or "",
        drive.company.industry if drive.company else "",
        drive.job_description or "",
        drive.eligible_branches or "",
    ]
    req_skills = drive.skill_list()
    parts.extend(req_skills * 2)
    return " ".join(p for p in parts if p).strip()


def recommend_drives_for_student(student, drives: list) -> list[dict]:
    """Compute TF-IDF cosine similarity + eligibility explanation for each drive.

    NOTE: The returned `similarity_score` measures profile-to-job text/skill
    similarity (0-100), NOT probability of selection.
    """
    if not drives:
        return []

    student_text = _student_profile_text(student) or "student"
    drive_texts = [_drive_text(d) or d.job_title or "job" for d in drives]

    corpus = [student_text] + drive_texts
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=3000)
    tfidf_matrix = vectorizer.fit_transform(corpus)
    cos_sims = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()

    student_skill_canon = {canonical_skill(s) for s in student.skill_names()}
    recommendations = []

    for idx, drive in enumerate(drives):
        elig = evaluate_student_for_drive(student, drive)
        req_skills = drive.skill_list()
        matching = [s for s in req_skills if canonical_skill(s) in student_skill_canon]
        missing = [s for s in req_skills if canonical_skill(s) not in student_skill_canon]

        text_sim_pct = float(cos_sims[idx]) * 100.0
        skill_overlap_pct = (len(matching) / len(req_skills) * 100.0) if req_skills else 100.0
        # Blended similarity metric: 55% explicit skill overlap + 45% TF-IDF cosine similarity
        combined_score = round(min(100.0, 0.55 * skill_overlap_pct + 0.45 * text_sim_pct), 1)

        if elig["eligible"]:
            if combined_score >= 70:
                expl = (
                    f"Strong profile match ({combined_score}% similarity) and you meet all eligibility criteria "
                    f"for {drive.job_title} at {drive.company.name if drive.company else 'this company'}."
                )
            else:
                expl = (
                    f"You are eligible for this drive. Text/skill similarity is {combined_score}%; "
                    f"highlight relevant projects to strengthen your application."
                )
        else:
            short_reason = elig["reasons"][0] if elig["reasons"] else "Criteria not fully met."
            expl = (
                f"Profile similarity is {combined_score}%, but you are currently not eligible: {short_reason}"
            )

        recommendations.append(
            {
                "drive_id": drive.id,
                "company_id": drive.company_id,
                "company_name": drive.company.name if drive.company else None,
                "company_industry": drive.company.industry if drive.company else None,
                "job_title": drive.job_title,
                "job_type": drive.job_type,
                "package_lpa": float(drive.package_lpa),
                "location": drive.location,
                "application_deadline": drive.application_deadline.isoformat() if drive.application_deadline else None,
                "similarity_score": combined_score,
                "tfidf_cosine_pct": round(text_sim_pct, 1),
                "skill_overlap_pct": round(skill_overlap_pct, 1),
                "matching_skills": matching,
                "missing_skills": missing,
                "eligibility_status": elig["status"],
                "eligible": elig["eligible"],
                "ineligibility_reasons": elig["reasons"],
                "explanation": expl,
                "score_disclaimer": "Match percentage reflects profile-to-job TF-IDF & skill similarity, not selection probability.",
            }
        )

    recommendations.sort(key=lambda r: (r["eligible"], r["similarity_score"]), reverse=True)
    return recommendations
