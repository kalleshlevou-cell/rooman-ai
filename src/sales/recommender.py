from typing import List, Dict

class ProductRecommendationAgent:
    """
    Suggests items based on user preferences.
    """
    def __init__(self):
        self.products = [
            {"id": 1, "name": "Python for Experts", "category": "books", "tags": ["coding", "ai"]},
            {"id": 2, "name": "Mechanical Keyboard", "category": "hardware", "tags": ["typing", "office"]},
            {"id": 3, "name": "Ergonomic Chair", "category": "furniture", "tags": ["office", "health"]},
            {"id": 4, "name": "Deep Learning Course", "category": "courses", "tags": ["ai", "math"]},
            {"id": 5, "name": "External SSD", "category": "hardware", "tags": ["storage", "tech"]}
        ]

    def recommend(self, preferences: List[str]) -> List[Dict]:
        """
        Simple tag-based matching.
        """
        recommendations = []
        pref_set = set(p.lower() for p in preferences)
        
        for p in self.products:
            prod_tags = set(t.lower() for t in p["tags"])
            overlap = pref_set.intersection(prod_tags)
            if overlap:
                # Add score based on overlap
                p_copy = p.copy()
                p_copy["match_score"] = len(overlap)
                recommendations.append(p_copy)
        
        # Sort by score
        return sorted(recommendations, key=lambda x: x["match_score"], reverse=True)

if __name__ == "__main__":
    agent = ProductRecommendationAgent()
    prefs = ["ai", "coding"]
    print(f"Recommendations for {prefs}:")
    for r in agent.recommend(prefs):
        print(f"- {r['name']} ({r['category']})")
