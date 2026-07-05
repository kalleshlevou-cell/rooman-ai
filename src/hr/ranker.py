"""
ranker.py
---------
ML-based candidate ranking using a trained GradientBoostingRegressor.

Feature vector per candidate (9 features):
  [0] combined_score       – NLP similarity (semantic + skill overlap)
  [1] semantic_score       – pure semantic similarity
  [2] skill_score          – Jaccard skill overlap
  [3] matched_skill_count  – absolute number of matched skills
  [4] years_experience     – estimated years of experience
  [5] education_level      – 0-6 ordinal (higher = more advanced degree)
  [6] skill_count_resume   – breadth of candidate skills
  [7] has_projects         – 0/1
  [8] has_certs            – 0/1

The model is trained on synthetic labelled data when no pre-trained model is
found, and then persisted to models/ranker.joblib for reuse.

Tradeoff notes:
  • GradientBoostingRegressor was chosen over LinearRegression because feature
    interactions matter (e.g., high experience + relevant skills > either alone).
  • RandomForest was considered but GBR gives slightly smoother score gradients,
    which is desirable for ranked lists.
  • A neural network would overfit on the small labelled dataset available here.
  • The model outputs a continuous "fit score" in [0,1] rather than a binary
    hire/no-hire decision, giving recruiters a ranked shortlist instead of a cutoff.
"""

from __future__ import annotations

import os
import numpy as np
import joblib
import pandas as pd
from pathlib import Path
from typing import List, Dict

MODEL_PATH = Path(__file__).parent.parent.parent / "models" / "ranker.joblib"


# ---------------------------------------------------------------------------
# Feature vector builder
# ---------------------------------------------------------------------------

def build_feature_vector(sim_result: Dict, resume_features: Dict, jd_features: Dict) -> np.ndarray:
    """
    Assemble the 9-element feature vector for the ranking model.
    """
    return np.array([
        sim_result["combined_score"],
        sim_result["semantic_score"],
        sim_result["skill_score"],
        len(sim_result["matched_skills"]),
        resume_features["years_experience"],
        max(resume_features["education_level"], 0),   # −1 → 0
        resume_features["skill_count"],
        int(resume_features["has_projects"]),
        int(resume_features["has_certs"]),
    ], dtype=float)


# ---------------------------------------------------------------------------
# Model training (synthetic data)
# ---------------------------------------------------------------------------

def _generate_synthetic_data(n: int = 800) -> tuple[np.ndarray, np.ndarray]:
    """
    Create synthetic training data to bootstrap the model.

    Label = weighted composite of the feature inputs, with noise.
    This gives the model a sensible prior before any real labelled data
    is available (cold-start solution).
    """
    rng = np.random.default_rng(42)

    combined   = rng.uniform(0.0, 1.0, n)
    semantic   = combined + rng.normal(0, 0.05, n)
    skill      = combined + rng.normal(0, 0.1, n)
    matched    = (skill * 20).clip(0, 20).astype(int)
    years      = rng.uniform(0, 20, n)
    edu        = rng.integers(0, 7, n)
    skill_cnt  = rng.integers(1, 40, n)
    proj       = rng.integers(0, 2, n)
    certs      = rng.integers(0, 2, n)

    X = np.column_stack([combined, semantic.clip(0,1), skill.clip(0,1),
                          matched, years, edu, skill_cnt, proj, certs])

    # Ground-truth label: weighted formula + noise
    y = (
        0.40 * combined
        + 0.20 * semantic.clip(0, 1)
        + 0.15 * skill.clip(0, 1)
        + 0.10 * (years / 20)
        + 0.08 * (edu / 6)
        + 0.07 * (skill_cnt / 40)
        + rng.normal(0, 0.03, n)
    ).clip(0, 1)

    return X, y


def train_model(save: bool = True):
    """Train GradientBoostingRegressor on synthetic data and optionally save it."""
    from sklearn.ensemble import GradientBoostingRegressor
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import mean_absolute_error

    X, y = _generate_synthetic_data()
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = GradientBoostingRegressor(
        n_estimators=200,
        max_depth=4,
        learning_rate=0.05,
        subsample=0.8,
        random_state=42,
    )
    model.fit(X_train, y_train)

    mae = mean_absolute_error(y_test, model.predict(X_test))
    print(f"[Ranker] Model trained | MAE on test set: {mae:.4f}")

    if save:
        MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(model, MODEL_PATH)
        print(f"[Ranker] Model saved → {MODEL_PATH}")

    return model


def load_or_train_model():
    """Load persisted model if available, otherwise train from scratch."""
    if MODEL_PATH.exists():
        model = joblib.load(MODEL_PATH)
        print(f"[Ranker] Loaded model from {MODEL_PATH}")
        return model
    print("[Ranker] No saved model found — training on synthetic data …")
    return train_model(save=True)


# ---------------------------------------------------------------------------
# Ranking
# ---------------------------------------------------------------------------

def rank_candidates(candidates: List[Dict]) -> List[Dict]:
    """
    Score and rank a list of candidate result dicts.

    Each dict must have keys: name, sim_result, resume_features, jd_features
    (as produced by agent.py).

    Returns the list sorted by final_score descending, with rank and
    percentage score added.
    """
    model = load_or_train_model()

    for c in candidates:
        fv = build_feature_vector(c["sim_result"], c["resume_features"], c["jd_features"])
        raw_score = float(model.predict(fv.reshape(1, -1))[0])
        c["ml_score"] = round(np.clip(raw_score, 0.0, 1.0), 4)
        # Blend ML score with combined NLP score for robustness
        c["final_score"] = round(0.7 * c["ml_score"] + 0.3 * c["sim_result"]["combined_score"], 4)

    ranked = sorted(candidates, key=lambda x: x["final_score"], reverse=True)

    for rank, c in enumerate(ranked, start=1):
        c["rank"] = rank
        c["score_pct"] = round(c["final_score"] * 100, 1)

    return ranked
