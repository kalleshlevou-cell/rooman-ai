import pytest
from src.ops.knowledge_base import KnowledgeBaseAgent
from pathlib import Path


def test_list_documents(tmp_path):
    docs_dir = tmp_path / "company_docs"
    docs_dir.mkdir()
    (docs_dir / "company_info.txt").write_text("Mission\nOur mission is AI.")
    (docs_dir / "product.txt").write_text("Product\nWe build agents.")

    agent = KnowledgeBaseAgent(docs_dir=str(docs_dir))
    docs = agent.list_documents()

    assert "company_info.txt" in docs
    assert "product.txt" in docs


def test_ask_returns_relevant_snippet(tmp_path):
    docs_dir = tmp_path / "company_docs"
    docs_dir.mkdir()
    (docs_dir / "company_info.txt").write_text("Mission\nOur mission is AI.")
    (docs_dir / "product.txt").write_text("Product\nWe build agents.")

    agent = KnowledgeBaseAgent(docs_dir=str(docs_dir))
    answer = agent.ask("What is our mission?")

    assert "Our mission is AI" in answer or "Our mission" in answer


def test_ask_includes_hr_policy_documents(tmp_path):
    company_dir = tmp_path / "company_docs"
    hr_dir = tmp_path / "hr_policies"
    company_dir.mkdir()
    hr_dir.mkdir()
    (company_dir / "company_info.txt").write_text("Overview\nWe are an AI company.")
    (hr_dir / "work_from_home.txt").write_text("## Work From Home\nEmployees may work from home two days per week with manager approval.")

    agent = KnowledgeBaseAgent(docs_dirs=[str(company_dir), str(hr_dir)])
    answer = agent.ask("Tell me about the work from home policy.")

    assert "work from home" in answer.lower() or "manager approval" in answer.lower()
