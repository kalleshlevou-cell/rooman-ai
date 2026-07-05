"""
similarity.py
-------------
NLP similarity scoring between a resume and a job description.

Two complementary signals are combined:
  1. Semantic similarity  – cosine similarity of sentence-transformer embeddings
                            (captures paraphrase / synonym matching)
  2. Skill overlap score  – Jaccard index of extracted skill sets
                            (hard keyword matching; highly interpretable)

Combined score:
    similarity_score = α * semantic + (1 - α) * skill_overlap
    (default α = 0.6 puts more weight on semantic understanding)
"""

from __future__ import annotations

import os
import numpy as np
import logging
from typing import Dict, List, Optional

# Ensure HF warning env vars are set before the model is imported.
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
os.environ.setdefault("HF_HUB_DISABLE_IMPLICIT_TOKEN", "1")
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
os.environ.setdefault("HF_HUB_DISABLE_UPDATE_CHECK", "1")
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("TQDM_DISABLE", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
os.environ.setdefault("TRANSFORMERS_NO_ADVISORY_WARNINGS", "1")

logging.getLogger("transformers").setLevel(logging.ERROR)
logging.getLogger("transformers.utils").setLevel(logging.ERROR)
logging.getLogger("huggingface_hub").setLevel(logging.ERROR)
logging.getLogger("sentence_transformers").setLevel(logging.ERROR)
logging.getLogger("datasets").setLevel(logging.ERROR)

# Lazy-loaded to avoid slow import at module level
_model = None
_MODEL_NAME = "all-MiniLM-L6-v2"  # lightweight, fast, good quality


def _get_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer(_MODEL_NAME)
    return _model


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def semantic_similarity(text_a: str, text_b: str) -> float:
    """
    Compute cosine similarity between the sentence-transformer embeddings
    of two texts. Returns a float in [0, 1].
    """
    model = _get_model()
    embeddings = model.encode([text_a, text_b], convert_to_numpy=True, normalize_embeddings=True)
    score = float(np.dot(embeddings[0], embeddings[1]))
    return max(0.0, min(1.0, score))


def skill_overlap_score(skills_resume: List[str], skills_jd: List[str]) -> float:
    """
    Jaccard similarity between two skill lists.
    Returns 0.0 if both are empty (avoids division-by-zero).
    """
    set_a = set(skills_resume)
    set_b = set(skills_jd)
    if not set_a and not set_b:
        return 0.0
    intersection = set_a & set_b
    union = set_a | set_b
    return len(intersection) / len(union)


def compute_similarity(
    resume_text: str,
    jd_text: str,
    resume_features: Dict,
    jd_features: Dict,
    alpha: float = 0.6,
) -> Dict:
    """
    Compute the combined similarity score and return a breakdown dict.

    Parameters
    ----------
    resume_text     : raw resume string
    jd_text         : raw job description string
    resume_features : output of feature_extractor.extract_features(resume_text)
    jd_features     : output of feature_extractor.extract_features(jd_text)
    alpha           : weight for semantic score (1-alpha goes to skill overlap)

    Returns
    -------
    dict with keys:
        semantic_score   : float [0,1]
        skill_score      : float [0,1]
        combined_score   : float [0,1]
        matched_skills   : list[str]
        missing_skills   : list[str]  – skills in JD but not resume
    """
    sem = semantic_similarity(resume_text, jd_text)
    skill = skill_overlap_score(resume_features["skills"], jd_features["skills"])
    combined = alpha * sem + (1 - alpha) * skill

    matched = list(resume_features["skill_set"] & jd_features["skill_set"])
    missing = list(jd_features["skill_set"] - resume_features["skill_set"])

    return {
        "semantic_score": round(sem, 4),
        "skill_score": round(skill, 4),
        "combined_score": round(combined, 4),
        "matched_skills": sorted(matched),
        "missing_skills": sorted(missing),
    }
