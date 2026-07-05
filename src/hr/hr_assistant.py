from src.core.rag import create_rag_engine
from src.core.parser import parse_resume # Can parse txt too
from pathlib import Path

class HRAssistantAgent:
    """
    Answers policy, leave, and benefits queries using RAG.
    """
    def __init__(self, policy_dir: str = "data/hr_policies"):
        self.rag = create_rag_engine()
        self.policy_dir = Path(policy_dir)
        self._index_policies()

    def _index_policies(self):
        """Load and index all policy documents."""
        if not self.policy_dir.exists():
            return
            
        docs = []
        for file in self.policy_dir.glob("*.txt"):
            content = file.read_text(encoding="utf-8")
            # Simple chunking by paragraph
            chunks = [p.strip() for p in content.split("\n\n") if p.strip()]
            docs.extend(chunks)
            
        self.rag.add_documents(docs)

    def answer(self, question: str) -> str:
        """Answer the user's question based on indexed policies."""
        results = self.rag.query(question, top_k=2)
        
        if not results or results[0][1] < 0.3:
            return "I'm sorry, I couldn't find specific information about that in our current policy documents. Please contact HR directly."
            
        context = "\n".join([f"- {res[0]}" for res in results])
        
        # In a real app, you'd feed this context to an LLM (GPT-4, etc.)
        # For this demo, we'll return the most relevant policy snippet.
        return f"Based on our policies:\n{context}\n\nDoes this answer your question?"

if __name__ == "__main__":
    agent = HRAssistantAgent()
    print("HR Assistant: Hello! How can I help you with policies today?")
    q = "How many days of annual leave do I have?"
    print(f"User: {q}")
    print(f"HR Assistant: {agent.answer(q)}")
