from src.core.database import get_connection
from src.core.nlp import compute_similarity # Could use for sentiment or grouping

class ReceptionAgent:
    """
    Simulates answering voice calls, converting to text, and storing in DB.
    """
    def __init__(self):
        pass

    def process_call(self, caller_name: str, voice_input: str):
        """
        In a real app, 'voice_input' would come from a Speech-to-Text API.
        We'll simulate the text conversion and store it.
        """
        # Simple sentiment heuristic
        lower = voice_input.lower()
        if any(word in lower for word in ["angry", "upset", "complaint", "bad", "disappointed"]):
            sentiment = "Negative"
        elif any(word in lower for word in ["happy", "great", "thank", "good", "excellent"]):
            sentiment = "Positive"
        else:
            sentiment = "Neutral"

        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO call_logs (caller_name, transcript, sentiment) VALUES (?, ?, ?)",
                (caller_name, voice_input, sentiment)
            )
            conn.commit()
            
        return f"Call from {caller_name} processed and logged. Sentiment detected: {sentiment}"

    def get_recent_calls(self, limit: int = 5):
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT caller_name, transcript, sentiment, timestamp FROM call_logs ORDER BY timestamp DESC LIMIT ?", (limit,))
            return cursor.fetchall()

if __name__ == "__main__":
    agent = ReceptionAgent()
    print(agent.process_call("Alice", "I am very happy with your service, thank you!"))
    print(agent.process_call("Bob", "This is a complaint, I am very upset about the delay."))
    print("\nRecent Calls:")
    for call in agent.get_recent_calls():
        print(f"{call[3]} | {call[0]}: {call[2]} - {call[1][:30]}...")
