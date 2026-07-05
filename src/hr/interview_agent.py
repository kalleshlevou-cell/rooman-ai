from src.core.nlp import compute_similarity # Reuse semantic similarity for evaluation
from typing import List, Dict

class InterviewAgent:
    """
    Simulates an interview process and evaluates candidate responses.
    """
    def __init__(self, job_title: str = "Software Engineer"):
        self.job_title = job_title
        self.questions = [
            "What is your experience with modern web frameworks?",
            f"Why do you want to work as a {job_title} at our company?",
            "Can you describe a challenging technical problem you solved?",
            "How do you handle conflict in a team environment?"
        ]
        self.current_q_idx = 0
        self.responses = []

    def get_next_question(self) -> str:
        if self.current_q_idx < len(self.questions):
            q = self.questions[self.current_q_idx]
            self.current_q_idx += 1
            return q
        return None

    def submit_response(self, response: str):
        self.responses.append(response)

    def evaluate(self) -> Dict:
        """
        Produce a summary evaluation of the candidate's answers.
        In a real scenario, this would use an LLM or specific keyword matching.
        """
        if not self.responses:
            return {"status": "error", "message": "No responses to evaluate."}
            
        avg_len = sum(len(r.split()) for r in self.responses) / len(self.responses)
        
        evaluation = {
            "completeness": "High" if avg_len > 30 else "Moderate" if avg_len > 15 else "Short",
            "engagement_score": min(10, round(avg_len / 5, 1)),
            "summary": f"Candidate provided {len(self.responses)} answers with an average length of {avg_len:.1f} words.",
            "overall_fit": "To be determined by hiring manager"
        }
        
        return evaluation

if __name__ == "__main__":
    agent = InterviewAgent()
    print(f"--- Interview for {agent.job_title} ---")
    while True:
        q = agent.get_next_question()
        if not q: break
        print(f"Agent: {q}")
        ans = "I have extensive experience with React and Node.js." # Placeholder
        print(f"Candidate: {ans}")
        agent.submit_response(ans)
    
    print("\nEvaluation Results:")
    print(agent.evaluate())
