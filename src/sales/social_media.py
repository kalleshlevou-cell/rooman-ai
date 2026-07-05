import random
from typing import Dict

class SocialMediaAgent:
    """
    Generates content ideas, daily captions, and plans.
    """
    def __init__(self, brand_name: str = "Rooman Project"):
        self.brand_name = brand_name
        self.topics = ["AI innovation", "Future of Work", "Coding Tips", "Office Life"]

    def generate_caption(self, topic: str = None) -> str:
        if not topic:
            topic = random.choice(self.topics)
        
        templates = [
            f"Ever wondered how {topic} will change your life? At {self.brand_name}, we're building the tools for tomorrow. #AI #Future",
            f"Checking in from the {self.brand_name} lab. Today's focus: {topic}. 🚀",
            f"Why {topic} matters more than ever in 2024. Tap the link in bio to read our latest thoughts! #{topic.replace(' ', '')}",
            f"Behind the scenes at {self.brand_name}. Can't wait to show you what we're doing with {topic}! ✨"
        ]
        
        return random.choice(templates)

    def generate_weekly_plan(self) -> Dict[str, str]:
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
        plan = {}
        for day in days:
            plan[day] = self.generate_caption()
        return plan

if __name__ == "__main__":
    agent = SocialMediaAgent()
    print("One-off Caption:")
    print(agent.generate_caption("Machine Learning"))
    
    print("\nWeekly Plan:")
    for day, caption in agent.generate_weekly_plan().items():
        print(f"{day}: {caption[:50]}...")
