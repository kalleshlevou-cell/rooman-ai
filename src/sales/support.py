class SupportAssistant:
    """
    Resolves common FAQs and escalates complex queries.
    """
    def __init__(self):
        self.faqs = {
            "shipping": "We offer standard (5-7 days) and express (1-2 days) shipping.",
            "refund": "Returns are accepted within 30 days of purchase with a receipt.",
            "hours": "Our support team is available Mon-Fri, 9am - 6pm EST.",
            "pricing": "Please visit our pricing page at /pricing for current rates."
        }

    def handle_query(self, query: str) -> str:
        lower = query.lower()
        
        # Simple keyword matching for FAQs
        for key, answer in self.faqs.items():
            if key in lower:
                return f"Auto-Response: {answer}"
        
        # Escalation trigger for complex queries
        return self._escalate(query)

    def _escalate(self, query: str) -> str:
        return f"Escalated to Human Agent: Your query '{query}' has been flagged for manual review. A support specialist will contact you shortly."

if __name__ == "__main__":
    agent = SupportAssistant()
    print(agent.handle_query("What is your refund policy?"))
    print(agent.handle_query("My engine is making a weird clicking sound when I turn left."))
