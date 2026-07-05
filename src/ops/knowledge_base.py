from src.core.rag import create_rag_engine
from src.core.pdf_utils import extract_text_from_pdf, extract_text_from_docx
from pathlib import Path
from typing import List

class KnowledgeBaseAgent:
    """
    Answers questions from company documents using RAG.
    """
    def __init__(self, docs_dir=None, docs_dirs=None):
        self.rag = create_rag_engine()
        if docs_dirs is None:
            docs_dirs = [docs_dir] if docs_dir is not None else ["data/company_docs", "data/hr_policies"]
        self.docs_dirs = [Path(d) for d in docs_dirs if d is not None]
        self._index_documents()

    def _index_documents(self):
        docs: List[str] = []

        for docs_dir in self.docs_dirs:
            if not docs_dir.exists():
                continue

            # Index existing text files
            for file in sorted(docs_dir.rglob("*.txt")):
                try:
                    content = file.read_text(encoding="utf-8")
                except Exception:
                    continue
                chunks = [p.strip() for p in content.split("\n\n") if p.strip()]
                docs.extend([f"[{file.name}] {chunk}" for chunk in chunks])

            # PDF files
            for pdf in sorted(docs_dir.rglob("*.pdf")):
                txt_path = pdf.with_suffix('.txt')
                text = None
                if txt_path.exists():
                    try:
                        text = txt_path.read_text(encoding='utf-8')
                    except Exception:
                        text = None
                else:
                    extracted = extract_text_from_pdf(str(pdf))
                    if extracted is not None:
                        try:
                            txt_path.write_text(extracted, encoding='utf-8')
                            text = extracted
                        except Exception:
                            text = extracted

                if text:
                    chunks = [p.strip() for p in text.split("\n\n") if p.strip()]
                    docs.extend([f"[{pdf.name}] {chunk}" for chunk in chunks])

            # DOCX files
            for docx in sorted(docs_dir.rglob("*.docx")):
                txt_path = docx.with_suffix('.txt')
                text = None
                if txt_path.exists():
                    try:
                        text = txt_path.read_text(encoding='utf-8')
                    except Exception:
                        text = None
                else:
                    extracted = extract_text_from_docx(str(docx))
                    if extracted is not None:
                        try:
                            txt_path.write_text(extracted, encoding='utf-8')
                            text = extracted
                        except Exception:
                            text = extracted

                if text:
                    chunks = [p.strip() for p in text.split("\n\n") if p.strip()]
                    docs.extend([f"[{docx.name}] {chunk}" for chunk in chunks])

        # Add to RAG index
        if docs:
            self.rag.add_documents(docs)

    def list_documents(self):
        """Return a list of indexed document filenames."""
        filenames = []
        for docs_dir in self.docs_dirs:
            if not docs_dir.exists():
                continue
            filenames.extend(str(file.name) for file in sorted(docs_dir.rglob("*.txt")))
        return filenames

    def ask(self, question: str) -> str:
        """Answer a question using a simple RAG-style pipeline:

        Steps:
        1) Convert question -> embedding
        2) Search similar document chunks (cosine similarity)
        3) Retrieve top results
        4) Generate a short synthesized answer using the retrieved contexts
        """
        # 1) Embed the question
        try:
            import numpy as np
            q_emb = self.rag.model.encode([question], convert_to_numpy=True)
        except Exception:
            # Fallback to engine.query if encoding/embedding isn't available
            results = self.rag.query(question, top_k=3)
            if not results or results[0][1] < 0.3:
                return "I don't have information about that in the company knowledge base."
            context = "\n".join([f"- {res[0]}" for res in results])
            return f"Knowledge Base Source:\n{context}"

        # 2) & 3) Search for similar chunks
        if self.rag.embeddings is None:
            return "The knowledge base is empty."

        # normalize embeddings
        norm_q = q_emb / np.linalg.norm(q_emb, axis=1, keepdims=True)
        norm_docs = self.rag.embeddings / np.linalg.norm(self.rag.embeddings, axis=1, keepdims=True)
        scores = np.dot(norm_q, norm_docs.T)[0]

        # get top indices
        top_k = 5
        idx = np.argsort(scores)[::-1][:top_k]
        results = [(self.rag.documents[i], float(scores[i])) for i in idx]

        # threshold check
        if not results or results[0][1] < 0.2:
            return "I don't have information about that in the company knowledge base."

        def normalize_tokens(text: str) -> set:
            import re
            stopwords = {
                "the", "is", "are", "a", "an", "in", "of", "to", "for",
                "and", "or", "our", "what", "when", "where", "how", "tell",
                "me", "about", "policy", "policies", "employee", "employees",
                "do", "get", "with", "from", "on", "at", "by", "per"
            }
            tokens = set(re.findall(r"\w+", text.lower()))
            return tokens - stopwords

        query_tokens = normalize_tokens(question)
        top_doc = results[0][0]
        top_text = top_doc.split('] ', 1)[-1] if '] ' in top_doc else top_doc
        doc_tokens = normalize_tokens(top_text)
        overlap = query_tokens & doc_tokens

        if not overlap and results[0][1] < 0.4:
            return "I don't have information about that in the company knowledge base."

        def extract_answer_text(text: str) -> str:
            lines = [line.strip() for line in text.splitlines() if line.strip()]
            body = [line for line in lines if not line.startswith('#')]
            if not body:
                return ""
            return ' '.join(body)

        for document, score in results:
            raw_text = document.split('] ', 1)[-1] if '] ' in document else document
            answer_text = extract_answer_text(raw_text)
            if answer_text:
                sentences = [s.strip() for s in answer_text.replace('\n', ' ').split('.') if s.strip()]
                if sentences:
                    return sentences[0] + '.'

        return "I don't have information about that in the company knowledge base."

if __name__ == "__main__":
    agent = KnowledgeBaseAgent()
    q = "What is the mission of the Rooman Project?"
    print(f"Q: {q}")
    print(f"A: {agent.ask(q)}")
