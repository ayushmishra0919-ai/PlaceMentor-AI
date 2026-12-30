"""Data Analytics & Business Intelligence Engine using Pandas, NumPy & SQL."""

from __future__ import annotations

import csv
import io
import numpy as np
import pandas as pd
from app.models import Application, Company, PlacementDrive, Student
from app.services.eligibility import evaluate_student_for_drive


def _build_filtered_frames(filters: dict):
    branch_filter = (filters.get("branch") or "").strip().upper()
    year_filter = (filters.get("academic_year") or "").strip()
    company_filter = filters.get("company_id")
    status_filter = (filters.get("placement_status") or "").strip().lower()

    students_q = Student.query.all()
    drives_q = PlacementDrive.query.all()
    companies_q = Company.query.all()
    apps_q = Application.query.all()

    student_rows = []
    for s in students_q:
        student_rows.append(
            {
                "id": s.id,
                "name": s.user.full_name if s.user else "",
                "roll_number": s.roll_number,
                "branch": (s.branch or "").upper(),
                "graduation_year": s.graduation_year,
                "cgpa": float(s.cgpa or 0.0),
                "active_backlogs": int(s.active_backlogs or 0),
                "placement_status": s.placement_status or "unplaced",
                "placed_package_lpa": float(s.placed_package_lpa) if s.placed_package_lpa else np.nan,
                "placed_company_name": s.placed_company_name or "",
                "obj": s,
            }
        )

    drive_rows = []
    for d in drives_q:
        drive_rows.append(
            {
                "id": d.id,
                "company_id": d.company_id,
                "company_name": d.company.name if d.company else "",
                "job_title": d.job_title,
                "package_lpa": float(d.package_lpa or 0.0),
                "academic_year": d.academic_year,
                "status": d.status,
                "openings": int(d.openings or 0),
                "obj": d,
            }
        )

    app_rows = []
    for a in apps_q:
        app_rows.append(
            {
                "id": a.id,
                "student_id": a.student_id,
                "student_branch": (a.student.branch or "").upper() if a.student else "",
                "student_status": a.student.placement_status if a.student else "unplaced",
                "drive_id": a.drive_id,
                "company_id": a.drive.company_id if a.drive else None,
                "company_name": a.drive.company.name if a.drive and a.drive.company else "",
                "academic_year": a.drive.academic_year if a.drive else "",
                "status": a.status,
                "offered_package_lpa": float(a.offered_package_lpa) if a.offered_package_lpa else np.nan,
                "applied_month": a.applied_at.strftime("%Y-%m") if a.applied_at else "",
                "applied_at": a.applied_at,
            }
        )

    sdf = pd.DataFrame(student_rows)
    ddf = pd.DataFrame(drive_rows)
    adf = pd.DataFrame(app_rows)

    if not sdf.empty:
        if branch_filter and branch_filter != "ALL":
            sdf = sdf[sdf["branch"] == branch_filter]
        if status_filter and status_filter != "all":
            sdf = sdf[sdf["placement_status"] == status_filter]

    if not ddf.empty:
        if year_filter and year_filter.upper() != "ALL":
            ddf = ddf[ddf["academic_year"] == year_filter]
        if company_filter and str(company_filter).isdigit():
            ddf = ddf[ddf["company_id"] == int(company_filter)]

    if not adf.empty:
        if branch_filter and branch_filter != "ALL":
            adf = adf[adf["student_branch"] == branch_filter]
        if status_filter and status_filter != "all":
            adf = adf[adf["student_status"] == status_filter]
        if year_filter and year_filter.upper() != "ALL":
            adf = adf[adf["academic_year"] == year_filter]
        if company_filter and str(company_filter).isdigit():
            adf = adf[adf["company_id"] == int(company_filter)]

    return sdf, ddf, adf, companies_q


def compute_analytics(filters: dict | None = None) -> dict:
    filters = filters or {}
    sdf, ddf, adf, companies_q = _build_filtered_frames(filters)

    total_students = int(len(sdf))
    if not sdf.empty:
        placed_df = sdf[sdf["placement_status"] == "placed"]
        placed_count = int(len(placed_df))
        unplaced_count = int((sdf["placement_status"] == "unplaced").sum())
        in_process_count = int((sdf["placement_status"] == "in_process").sum())
        packages = placed_df["placed_package_lpa"].dropna()
        avg_package = round(float(packages.mean()), 2) if not packages.empty else 0.0
        highest_package = round(float(packages.max()), 2) if not packages.empty else 0.0
        median_package = round(float(packages.median()), 2) if not packages.empty else 0.0
    else:
        placed_count = unplaced_count = in_process_count = 0
        avg_package = highest_package = median_package = 0.0

    placement_pct = round((placed_count / total_students) * 100.0, 2) if total_students else 0.0

    total_companies = len(companies_q)
    active_drives = int((ddf["status"] == "open").sum()) if not ddf.empty else 0
    total_drives = int(len(ddf))

    # Branch-wise placement breakdown
    branch_analytics = []
    if not sdf.empty:
        for branch, grp in sdf.groupby("branch"):
            b_total = int(len(grp))
            b_placed = int((grp["placement_status"] == "placed").sum())
            b_pkgs = grp[grp["placement_status"] == "placed"]["placed_package_lpa"].dropna()
            branch_analytics.append(
                {
                    "branch": branch,
                    "total_students": b_total,
                    "placed_students": b_placed,
                    "unplaced_students": b_total - b_placed,
                    "placement_rate": round((b_placed / b_total) * 100.0, 1) if b_total else 0.0,
                    "avg_package_lpa": round(float(b_pkgs.mean()), 2) if not b_pkgs.empty else 0.0,
                    "avg_cgpa": round(float(grp["cgpa"].mean()), 2),
                }
            )
        branch_analytics.sort(key=lambda x: x["placement_rate"], reverse=True)

    # Company-wise recruitment breakdown
    company_analytics = []
    if not adf.empty:
        for company_name, grp in adf.groupby("company_name"):
            selected_grp = grp[grp["status"].isin(["selected", "offered"])]
            pkgs = selected_grp["offered_package_lpa"].dropna()
            company_analytics.append(
                {
                    "company_name": company_name,
                    "total_applications": int(len(grp)),
                    "shortlisted": int((grp["status"].isin(["shortlisted", "interviewing", "offered", "selected"])).sum()),
                    "selected": int(len(selected_grp)),
                    "avg_package_lpa": round(float(pkgs.mean()), 2) if not pkgs.empty else 0.0,
                }
            )
        company_analytics.sort(key=lambda x: x["selected"], reverse=True)

    # Monthly placement & application trends
    monthly_trends = []
    if not adf.empty:
        for month, grp in adf.groupby("applied_month"):
            if not month:
                continue
            selected = int(grp["status"].isin(["selected", "offered"]).sum())
            shortlisted = int(grp["status"].isin(["shortlisted", "interviewing", "offered", "selected"]).sum())
            monthly_trends.append(
                {
                    "month": month,
                    "applications": int(len(grp)),
                    "shortlisted": shortlisted,
                    "selected": selected,
                }
            )
        monthly_trends.sort(key=lambda x: x["month"])

    # CGPA vs placement distribution (bucketed)
    cgpa_analysis = []
    if not sdf.empty:
        bins = [0.0, 6.0, 7.0, 8.0, 9.0, 10.01]
        labels = ["< 6.0", "6.0 - 6.99", "7.0 - 7.99", "8.0 - 8.99", "9.0 - 10.0"]
        sdf_copy = sdf.copy()
        sdf_copy["cgpa_band"] = pd.cut(sdf_copy["cgpa"], bins=bins, labels=labels, right=False)
        for label in labels:
            grp = sdf_copy[sdf_copy["cgpa_band"] == label]
            total_band = int(len(grp))
            placed_band = int((grp["placement_status"] == "placed").sum())
            cgpa_analysis.append(
                {
                    "cgpa_band": label,
                    "total": total_band,
                    "placed": placed_band,
                    "unplaced": total_band - placed_band,
                    "placement_rate": round((placed_band / total_band) * 100.0, 1) if total_band else 0.0,
                }
            )

    # Eligible vs Ineligible students (across active/filtered drives)
    eligible_pairs = 0
    ineligible_pairs = 0
    eligible_unique_students = set()
    if not sdf.empty and not ddf.empty:
        open_drives = ddf[ddf["status"] == "open"]["obj"].tolist() or ddf["obj"].tolist()
        for stu_obj in sdf["obj"].tolist():
            any_elig = False
            for drv_obj in open_drives:
                res = evaluate_student_for_drive(stu_obj, drv_obj)
                if res["eligible"]:
                    eligible_pairs += 1
                    any_elig = True
                else:
                    ineligible_pairs += 1
            if any_elig:
                eligible_unique_students.add(stu_obj.id)

    eligibility_summary = {
        "eligible_students": len(eligible_unique_students),
        "ineligible_students": max(0, total_students - len(eligible_unique_students)),
        "eligible_drive_pairs": eligible_pairs,
        "ineligible_drive_pairs": ineligible_pairs,
    }

    # Application conversion funnel
    total_apps = int(len(adf))
    shortlisted_apps = int(adf["status"].isin(["shortlisted", "interviewing", "offered", "selected"]).sum()) if not adf.empty else 0
    interviewing_apps = int(adf["status"].isin(["interviewing", "offered", "selected"]).sum()) if not adf.empty else 0
    selected_apps = int(adf["status"].isin(["offered", "selected"]).sum()) if not adf.empty else 0

    conversion_funnel = [
        {"stage": "Applied", "count": total_apps, "rate_pct": 100.0 if total_apps else 0.0},
        {
            "stage": "Shortlisted",
            "count": shortlisted_apps,
            "rate_pct": round((shortlisted_apps / total_apps) * 100.0, 1) if total_apps else 0.0,
        },
        {
            "stage": "Interviewing",
            "count": interviewing_apps,
            "rate_pct": round((interviewing_apps / total_apps) * 100.0, 1) if total_apps else 0.0,
        },
        {
            "stage": "Selected / Offered",
            "count": selected_apps,
            "rate_pct": round((selected_apps / total_apps) * 100.0, 1) if total_apps else 0.0,
        },
    ]

    # Filter options from actual DB records
    all_branches = sorted({(s.branch or "").upper() for s in Student.query.all() if s.branch})
    all_years = sorted({d.academic_year for d in PlacementDrive.query.all() if d.academic_year})
    all_companies = [{"id": c.id, "name": c.name} for c in sorted(companies_q, key=lambda c: c.name)]

    return {
        "overview": {
            "total_students": total_students,
            "placed_students": placed_count,
            "unplaced_students": unplaced_count,
            "in_process_students": in_process_count,
            "placement_percentage": placement_pct,
            "average_package_lpa": avg_package,
            "highest_package_lpa": highest_package,
            "median_package_lpa": median_package,
            "total_companies": total_companies,
            "active_drives": active_drives,
            "total_drives": total_drives,
            "total_applications": total_apps,
            "conversion_rate_pct": round((selected_apps / total_apps) * 100.0, 1) if total_apps else 0.0,
        },
        "branch_analytics": branch_analytics,
        "company_analytics": company_analytics,
        "monthly_trends": monthly_trends,
        "cgpa_analysis": cgpa_analysis,
        "eligibility_summary": eligibility_summary,
        "conversion_funnel": conversion_funnel,
        "filter_options": {
            "branches": all_branches,
            "academic_years": all_years,
            "companies": all_companies,
        },
        "applied_filters": filters,
    }


def generate_placement_csv(filters: dict | None = None, report_type: str = "students") -> tuple[str, str]:
    """Generate RFC-4180 CSV string for placement reports."""
    sdf, ddf, adf, _ = _build_filtered_frames(filters or {})
    output = io.StringIO()
    writer = csv.writer(output)

    if report_type == "applications":
        filename = "placementor_applications_report.csv"
        writer.writerow(
            [
                "Application ID",
                "Student Branch",
                "Company",
                "Academic Year",
                "Status",
                "Offered Package (LPA)",
                "Applied Month",
            ]
        )
        for _, row in adf.iterrows():
            writer.writerow(
                [
                    row["id"],
                    row["student_branch"],
                    row["company_name"],
                    row["academic_year"],
                    row["status"],
                    "" if pd.isna(row["offered_package_lpa"]) else row["offered_package_lpa"],
                    row["applied_month"],
                ]
            )
    elif report_type == "drives":
        filename = "placementor_drives_report.csv"
        writer.writerow(
            ["Drive ID", "Company", "Job Title", "Package (LPA)", "Academic Year", "Openings", "Status"]
        )
        for _, row in ddf.iterrows():
            writer.writerow(
                [
                    row["id"],
                    row["company_name"],
                    row["job_title"],
                    row["package_lpa"],
                    row["academic_year"],
                    row["openings"],
                    row["status"],
                ]
            )
    else:
        filename = "placementor_students_report.csv"
        writer.writerow(
            [
                "Roll Number",
                "Student Name",
                "Branch",
                "Graduation Year",
                "CGPA",
                "Active Backlogs",
                "Placement Status",
                "Placed Company",
                "Package (LPA)",
            ]
        )
        for _, row in sdf.iterrows():
            writer.writerow(
                [
                    row["roll_number"],
                    row["name"],
                    row["branch"],
                    row["graduation_year"],
                    row["cgpa"],
                    row["active_backlogs"],
                    row["placement_status"],
                    row["placed_company_name"],
                    "" if pd.isna(row["placed_package_lpa"]) else row["placed_package_lpa"],
                ]
            )

    return output.getvalue(), filename
