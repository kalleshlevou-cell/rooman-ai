"""
feature_extractor.py
--------------------
Extracts structured features from raw resume / JD text:
  - Skills (matched against a curated skill taxonomy)
  - Years of experience (heuristic from date ranges)
  - Education level (highest degree detected)
  - Section presence (summary, projects, certifications…)
"""

import re
from typing import Dict, List

# ---------------------------------------------------------------------------
# Skill taxonomy – extend as needed
# ---------------------------------------------------------------------------
SKILL_TAXONOMY: Dict[str, List[str]] = {
    "programming": [
        "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust",
        "ruby", "php", "swift", "kotlin", "scala", "r", "matlab", "perl", "dart",
    ],
    "web": [
        "html", "css", "react", "angular", "vue", "node", "nodejs", "django",
        "flask", "fastapi", "spring", "express", "nextjs", "graphql", "rest",
        "tailwind", "bootstrap", "sass", "webpack", "vite",
    ],
    "data_ml": [
        "machine learning", "deep learning", "nlp", "natural language processing",
        "computer vision", "tensorflow", "pytorch", "keras", "scikit-learn",
        "pandas", "numpy", "spark", "hadoop", "sql", "nosql", "mongodb",
        "postgresql", "mysql", "data analysis", "statistics", "seaborn",
        "matplotlib", "tableau", "power bi", "snowflake", "databricks",
        "transformers", "opencv", "llm", "langchain",
    ],
    "cloud_devops": [
        "aws", "azure", "gcp", "google cloud", "docker", "kubernetes", "ci/cd",
        "jenkins", "github actions", "terraform", "ansible", "linux", "bash",
        "prometheus", "grafana", "nginx", "redis",
    ],
    "soft_skills": [
        "leadership", "communication", "teamwork", "problem solving",
        "project management", "agile", "scrum", "kanban", "presentation",
        "critical thinking", "mentoring", "customer service",
    ],
}

# Flatten taxonomy for quick lookup
ALL_SKILLS: List[str] = [s for group in SKILL_TAXONOMY.values() for s in group]

# Education level hierarchy (higher index = higher level)
EDUCATION_LEVELS = ["high school", "associate", "bachelor", "master", "mba", "phd", "doctorate"]


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def extract_features(text: str) -> Dict:
    """
    Return a feature dictionary for a resume or job description.

    Keys
    ----
    skills          : list[str]  – matched skills (lower-cased)
    skill_count     : int
    skill_set       : set[str]   – for fast intersection
    years_experience: float      – estimated total years
    education_level : int        – 0-6 index into EDUCATION_LEVELS (−1 if none)
    education_label : str
    has_summary     : bool
    has_projects    : bool
    has_certs       : bool
    word_count      : int
    """
    lower = text.lower()

    skills = _extract_skills(lower)
    years = _extract_experience_years(lower)
    edu_idx, edu_label = _extract_education(lower)

    return {
        "skills": skills,
        "skill_count": len(skills),
        "skill_set": set(skills),
        "years_experience": years,
        "education_level": edu_idx,
        "education_label": edu_label,
        "has_summary": bool(re.search(r"\b(summary|profile|objective)\b", lower)),
        "has_projects": bool(re.search(r"\bproject(s)?\b", lower)),
        "has_certs": bool(re.search(r"\b(certif|credential|licensed)\w*\b", lower)),
        "word_count": len(text.split()),
    }


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _extract_skills(lower_text: str) -> List[str]:
    found = []
    for skill in ALL_SKILLS:
        # Use word-boundary matching; handle multi-word skills too
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, lower_text):
            found.append(skill)
    return sorted(set(found))


def _extract_experience_years(lower_text: str) -> float:
    """
    Heuristic: look for explicit "X years of experience" statements first,
    then fall back to counting date ranges in the format YYYY – YYYY or YYYY-YYYY.
    """
    # Pattern 1: "5+ years", "3 years of experience", "over 4 years"
    explicit = re.findall(
        r"(\d+(?:\.\d+)?)\s*\+?\s*years?\s*(?:of\s+)?(?:experience|exp\.?)?",
        lower_text,
    )
    if explicit:
        return float(max(explicit, key=float))

    # Pattern 2: date ranges  "2018 - 2022"  or  "Jan 2019 – Present"
    # Matches: 2018-2022, 2018 - 2022, 2018 to 2022, Jan 2018 - Present
    year_ranges = re.findall(
        r"((?:19|20)\d{2})\s*(?:-|–|to)\s*((?:19|20)\d{2}|present|current|now)",
        lower_text,
    )
    
    if year_ranges:
        current_year = 2024  # Standardising current year
        total = 0.0
        # Sort and merge overlapping ranges to avoid double-counting
        intervals = []
        for start, end in year_ranges:
            s_year = int(start)
            e_year = current_year if end in ("present", "current", "now") else int(end)
            if e_year >= s_year:
                intervals.append((s_year, e_year))
        
        if not intervals:
            return 0.0
            
        intervals.sort()
        merged = [intervals[0]]
        for next_start, next_end in intervals[1:]:
            last_start, last_end = merged[-1]
            if next_start <= last_end:
                merged[-1] = (last_start, max(last_end, next_end))
            else:
                merged.append((next_start, next_end))
        
        total = sum(e - s for s, e in merged)
        return round(float(total), 1)

    return 0.0


def _extract_education(lower_text: str):
    """Return (index, label) for the highest detected degree."""
    found_idx = -1
    found_label = "unknown"
    for idx, level in enumerate(EDUCATION_LEVELS):
        if re.search(r"\b" + re.escape(level) + r"\b", lower_text):
            if idx > found_idx:
                found_idx = idx
                found_label = level
    return found_idx, found_label
