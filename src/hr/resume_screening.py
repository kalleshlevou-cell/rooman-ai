"""
agent.py
--------
ResumeScreeningAgent – the main orchestrator.

Workflow:
  1. Parse job description
  2. Parse each resume
  3. Extract features from all texts
  4. Compute NLP similarity scores
  5. Run ML ranker
  6. Return ranked candidate list
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import List, Dict, Optional

from src.core.parser import parse_resume, parse_job_description
from src.hr.feature_extractor import extract_features
from src.core.nlp import compute_similarity
from src.hr.ranker import rank_candidates


class ResumeScreeningAgent:
    """
    Screens and ranks candidates against a job description.

    Parameters
    ----------
    jd_path : str
        Path to the job description file (.txt / .pdf / .docx).
    resume_dir : str
        Directory containing resume files to screen.
    alpha : float
        Weight for semantic similarity vs skill overlap (default 0.6).
    """

    def __init__(self, jd_path: str, resume_dir: str, alpha: float = 0.6):
        self.jd_path = jd_path
        self.resume_dir = Path(resume_dir)
        self.alpha = alpha

        # Parse and featurise the JD once
        self.jd_text = parse_job_description(jd_path)
        self.jd_features = extract_features(self.jd_text)

    def screen(self, top_n: Optional[int] = None) -> List[Dict]:
        """
        Screen all resumes in resume_dir and return a ranked list.

        Parameters
        ----------
        top_n : int, optional
            If provided, return only the top-N candidates.

        Returns
        -------
        list[dict]  Each dict contains:
            rank, name, file, score_pct, final_score, ml_score,
            sim_result, resume_features, jd_features
        """
        supported = {".pdf", ".docx", ".txt"}
        resume_files = [
            f for f in self.resume_dir.iterdir()
            if f.suffix.lower() in supported
        ]

        if not resume_files:
            raise FileNotFoundError(
                f"No supported resume files found in '{self.resume_dir}'. "
                "Supported formats: .pdf, .docx, .txt"
            )

        candidates = []
        for rf in resume_files:
            try:
                resume_text = parse_resume(str(rf))
                resume_features = extract_features(resume_text)
                sim_result = compute_similarity(
                    resume_text, self.jd_text,
                    resume_features, self.jd_features,
                    alpha=self.alpha,
                )
                explanation = self.explain_fit(resume_features, sim_result)
                candidates.append({
                    "name": rf.stem,
                    "file": str(rf),
                    "resume_text": resume_text,
                    "resume_features": resume_features,
                    "jd_features": self.jd_features,
                    "sim_result": sim_result,
                    "explanation": explanation,
                })
            except Exception as e:
                print(f"[Agent] Warning: skipping '{rf.name}' — {e}")

        if not candidates:
            raise RuntimeError("All resumes failed to parse. Check file integrity.")

        ranked = rank_candidates(candidates)

        return ranked[:top_n] if top_n else ranked

    def explain_fit(self, rf: Dict, sim: Dict) -> str:
        """Generate a human-readable explanation of why a candidate is a good/poor fit."""
        reasons = []

        # 1. Experience
        jd_yrs = self.jd_features.get("years_experience", 0)
        res_yrs = rf.get("years_experience", 0)
        if res_yrs >= jd_yrs and jd_yrs > 0:
            reasons.append(f"Strong experience ({res_yrs} yrs)")
        elif res_yrs > 0:
            reasons.append(f"Developing experience ({res_yrs} yrs)")

        # 2. Education
        if rf["education_level"] >= self.jd_features["education_level"] and rf["education_level"] > 1:
            reasons.append(f"Education match ({rf['education_label']})")

        # 3. Skills
        matched = sim["matched_skills"]
        if len(matched) >= 5:
            reasons.append(f"Strong skill match ({len(matched)} keys)")
        elif len(matched) > 0:
            reasons.append(f"Partial skill match ({len(matched)} keys)")

        # 4. Semantic
        if sim["semantic_score"] > 0.7:
            reasons.append("High semantic relevance")

        if not reasons:
            return "Minimal overlap with requirements."

        return ". ".join(reasons) + "."
