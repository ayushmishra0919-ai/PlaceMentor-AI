"""ML-based Placement Prediction Pipeline (Scikit-learn).

IMPORTANT ETHICAL & DATA INTEGRITY SAFEGUARDS:
- Trains strictly on actual database records of students with finalized outcome
  status ('placed' vs 'unplaced'). Excludes 'in_process' to avoid ambiguous labels.
- Excludes post-outcome fields (e.g., placed_package_lpa, placed_company_name) to
  prevent target/data leakage.
- Uses stratified train/test splitting and a scikit-learn Pipeline (imputation,
  scaling/one-hot encoding inside the pipeline only).
- Safely refuses to return misleading probability estimates if training data is
  insufficient or single-class.
- Always attaches a clear disclaimer that predictions are statistical estimates,
  not guarantees, and demo data does not represent real historical placements.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from app.models import Student

NUMERIC_FEATURES = [
    "cgpa",
    "active_backlogs",
    "skills_count",
    "projects_count",
    "certifications_count",
    "internship_count",
    "internship_months",
]
CATEGORICAL_FEATURES = ["branch"]
MIN_TRAINING_SAMPLES = 20
MIN_PER_CLASS = 5


def _load_student_dataframe() -> pd.DataFrame:
    students = Student.query.all()
    rows = []
    for s in students:
        if s.placement_status not in ("placed", "unplaced"):
            continue
        rows.append(
            {
                "cgpa": float(s.cgpa or 0.0),
                "active_backlogs": int(s.active_backlogs or 0),
                "skills_count": len(s.skills),
                "projects_count": len(s.projects),
                "certifications_count": len(s.certifications),
                "internship_count": int(s.internship_count or 0),
                "internship_months": int(s.internship_months or 0),
                "branch": (s.branch or "OTHER").upper(),
                "target": 1 if s.placement_status == "placed" else 0,
            }
        )
    return pd.DataFrame(rows)


def _build_pipeline() -> Pipeline:
    preprocessor = ColumnTransformer(
        transformers=[
            (
                "num",
                Pipeline(
                    [
                        ("imputer", SimpleImputer(strategy="median")),
                        ("scaler", StandardScaler()),
                    ]
                ),
                NUMERIC_FEATURES,
            ),
            (
                "cat",
                Pipeline(
                    [
                        ("imputer", SimpleImputer(strategy="most_frequent")),
                        ("encoder", OneHotEncoder(handle_unknown="ignore")),
                    ]
                ),
                CATEGORICAL_FEATURES,
            ),
        ]
    )
    return Pipeline(
        [
            ("preprocess", preprocessor),
            (
                "clf",
                RandomForestClassifier(
                    n_estimators=120,
                    max_depth=6,
                    min_samples_leaf=2,
                    random_state=42,
                    class_weight="balanced",
                ),
            ),
        ]
    )


def train_and_evaluate() -> dict:
    """Train RandomForest pipeline strictly on database student records & evaluate."""
    df = _load_student_dataframe()
    total = len(df)
    pos_count = int((df["target"] == 1).sum()) if not df.empty else 0
    neg_count = int((df["target"] == 0).sum()) if not df.empty else 0

    disclaimer = (
        "Placement prediction is a statistical estimate, NOT a guarantee. "
        "If the database contains synthetic demo records, model outputs are for demonstration "
        "only and do not reflect real college placement history."
    )

    if total < MIN_TRAINING_SAMPLES or pos_count < MIN_PER_CLASS or neg_count < MIN_PER_CLASS:
        return {
            "model_ready": False,
            "reason": (
                f"Insufficient labeled data to train reliably. Found {total} finalized records "
                f"({pos_count} placed, {neg_count} unplaced). Requires at least {MIN_TRAINING_SAMPLES} "
                f"records and {MIN_PER_CLASS} per class."
            ),
            "dataset_summary": {
                "total_samples": total,
                "placed_count": pos_count,
                "unplaced_count": neg_count,
            },
            "disclaimer": disclaimer,
            "pipeline": None,
        }

    X = df[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    y = df["target"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    pipeline = _build_pipeline()
    pipeline.fit(X_train, y_train)

    y_pred = pipeline.predict(X_test)
    y_proba = pipeline.predict_proba(X_test)[:, 1]

    metrics = {
        "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
        "precision": round(float(precision_score(y_test, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_test, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_test, y_pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, y_proba)), 4) if len(set(y_test)) > 1 else None,
        "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
    }

    # Feature importance extraction
    pre = pipeline.named_steps["preprocess"]
    clf = pipeline.named_steps["clf"]
    feature_names = []
    feature_names.extend(NUMERIC_FEATURES)
    cat_encoder = pre.named_transformers_["cat"].named_steps["encoder"]
    feature_names.extend(cat_encoder.get_feature_names_out(CATEGORICAL_FEATURES).tolist())

    importances = clf.feature_importances_
    ranked = sorted(
        [
            {"feature": name.replace("branch_", "Branch: "), "importance": round(float(imp), 4)}
            for name, imp in zip(feature_names, importances)
        ],
        key=lambda x: x["importance"],
        reverse=True,
    )

    return {
        "model_ready": True,
        "algorithm": "RandomForestClassifier (Scikit-learn Pipeline)",
        "dataset_summary": {
            "total_samples": total,
            "train_samples": int(len(X_train)),
            "test_samples": int(len(X_test)),
            "placed_count": pos_count,
            "unplaced_count": neg_count,
            "leakage_guard": "Excluded post-outcome fields (placed_package_lpa, placed_company_name); scaling/encoding fit only inside train split.",
        },
        "metrics": metrics,
        "feature_importances": ranked[:10],
        "disclaimer": disclaimer,
        "pipeline": pipeline,
    }


def predict_placement(features: dict) -> dict:
    """Return evaluation metrics and (only if model_ready) estimated probability."""
    result = train_and_evaluate()
    pipeline = result.pop("pipeline", None)

    if not result["model_ready"] or pipeline is None:
        return {
            **result,
            "prediction": None,
        }

    row = pd.DataFrame(
        [
            {
                "cgpa": float(features.get("cgpa") or 0.0),
                "active_backlogs": int(features.get("active_backlogs") or 0),
                "skills_count": int(features.get("skills_count") or 0),
                "projects_count": int(features.get("projects_count") or 0),
                "certifications_count": int(features.get("certifications_count") or 0),
                "internship_count": int(features.get("internship_count") or 0),
                "internship_months": int(features.get("internship_months") or 0),
                "branch": str(features.get("branch") or "CSE").upper(),
            }
        ]
    )

    proba = float(pipeline.predict_proba(row)[0][1])
    pct = round(proba * 100.0, 1)
    if pct >= 70:
        band = "Strong Estimate"
    elif pct >= 45:
        band = "Moderate Estimate"
    else:
        band = "Needs Strengthening"

    return {
        **result,
        "input_features": row.iloc[0].to_dict(),
        "prediction": {
            "estimated_probability_pct": pct,
            "predicted_class": "likely_placed" if proba >= 0.5 else "at_risk",
            "estimate_band": band,
        },
    }
