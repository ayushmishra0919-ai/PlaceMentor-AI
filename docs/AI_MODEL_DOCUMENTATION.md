# PlaceMentor AI — AI & Machine Learning Documentation

All AI/ML modules live under `backend/app/ai/` and execute real Python processing — zero hardcoded fake outputs.

## 1. AI Resume Analyzer (`resume_analyzer.py`)
- **Input**: PDF (`pypdf`), DOCX (`python-docx`), or raw pasted text, plus optional target drive/role required skills.
- **Pipeline**:
  1. Secure file extension & magic-byte validation (`%PDF` / `PK\x03\x04`), size limit 5 MB.
  2. Multi-page PDF / paragraph+table DOCX text extraction.
  3. Regex & synonym-aware extraction of programming languages, technical/soft skills, education, projects, certifications, experience, and contact signals (email, phone, GitHub, LinkedIn, CGPA).
  4. Canonical skill comparison against target drive requirements (matched vs missing).
  5. Transparent heuristic quality score (0–100) with actionable improvement suggestions.

## 2. Job Recommendation Engine (`recommender.py`)
- **Algorithm**: Scikit-learn `TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=3000)` + `cosine_similarity`.
- **Scoring**: `combined_score = 0.55 * skill_overlap_pct + 0.45 * tfidf_cosine_pct`.
- **Ethical Note**: Displayed explicitly as profile-to-job **similarity**, *never* as probability of selection.

## 3. Skill Gap Analyzer (`skill_gap.py`)
- Compares student profile skills (with proficiency levels) + active resume extracted skills against either a live placement drive or preset role requirements.
- Outputs matched skills, missing skills, skills needing improvement (`beginner` or unverified resume-only), readiness score, and a prioritized learning roadmap.
- Persists every report to `skill_gap_reports`.

## 4. Placement Assistant Chatbot (`chatbot.py`)
- Retrieves live factual context from the SQL database (student CGPA, backlogs, skills, eligible/ineligible open drives, application statuses & rounds).
- Calls OpenAI or Gemini **only** when configured via `.env` (`LLM_PROVIDER`, `OPENAI_API_KEY` / `GEMINI_API_KEY`).
- Otherwise transparently executes the local DB-backed knowledge retriever and returns a visible disclosure badge (`mode: "local_fallback"`).

## 5. Interview Preparation (`interview_prep.py`)
- Covers 7 domains: **Python, SQL, OOP, Data Analytics, QA Testing, Software Development, HR**.
- Supports difficulty filtering (`easy`, `medium`, `hard`) and optional LLM generation with honest local question-bank fallback.

## 6. Placement Prediction (`predictor.py`)
- **Algorithm**: `RandomForestClassifier(n_estimators=120, max_depth=6, min_samples_leaf=2, class_weight="balanced", random_state=42)` wrapped inside a Scikit-learn `Pipeline` + `ColumnTransformer`.
- **Features**: `cgpa`, `active_backlogs`, `skills_count`, `projects_count`, `certifications_count`, `internship_count`, `internship_months`, `branch` (One-Hot Encoded).
- **Leakage Prevention**:
  - Excludes post-outcome columns (`placed_package_lpa`, `placed_company_name`).
  - Excludes ambiguous `in_process` students.
  - Fits `SimpleImputer`, `StandardScaler`, and `OneHotEncoder` strictly on the training split (75/25 stratified).
- **Insufficient Data Guard**: Requires `>= 20` labeled records and `>= 5` per class; otherwise refuses to fabricate probabilities.
- **Metrics Reported**: Accuracy, Precision, Recall, F1 Score, ROC-AUC, Confusion Matrix, and Feature Importances.
- **Disclosure**: Always labeled as a statistical estimate, not a guarantee, and synthetic demo data does not represent real historical placements.
