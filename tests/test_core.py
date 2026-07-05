import pytest
from src.parser import _clean
from src.feature_extractor import _extract_skills, _extract_experience_years, _extract_education

def test_text_cleaning():
    raw = "Hello   World\n\n\nNew   Line\x01"
    cleaned = _clean(raw)
    assert cleaned == "Hello World\n\nNew Line"

def test_skill_extraction():
    text = "I am an expert in Python, Pytorch, and Machine Learning."
    skills = _extract_skills(text.lower())
    assert "python" in skills
    assert "pytorch" in skills
    assert "machine learning" in skills
    assert "java" not in skills

def test_experience_extraction_explicit():
    text = "I have 5.5 years of experience in AI."
    yrs = _extract_experience_years(text.lower())
    assert yrs == 5.5

def test_experience_extraction_ranges():
    # 2018-2020 (2 yrs) and 2021-Present (3 yrs based on current_year=2024)
    text = "Company A: 2018 - 2020. Company B: 2021 to Present."
    yrs = _extract_experience_years(text.lower())
    assert yrs == 5.0

def test_education_extraction():
    text = "I have a Master of Science and a Bachelor's degree."
    idx, label = _extract_education(text.lower())
    assert label == "master"
    assert idx == 3
