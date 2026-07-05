from datetime import datetime, timedelta

class MeetingSchedulerAgent:
    """
    Auto-schedules meetings using Mock Calendar APIs.
    """
    def __init__(self):
        self.mock_calendar = [] # List of events

    def schedule_meeting(self, title: str, start_time: str, duration_minutes: int = 30):
        """
        start_time should be in format 'YYYY-MM-DD HH:MM'
        """
        try:
            start_dt = datetime.strptime(start_time, "%Y-%m-%d %H:%M")
            end_dt = start_dt + timedelta(minutes=duration_minutes)
            
            # Check for conflicts in mock calendar
            for event in self.mock_calendar:
                if (start_dt < event['end'] and end_dt > event['start']):
                    return f"Conflict detected with '{event['title']}' at {event['start']}"
            
            new_event = {
                "title": title,
                "start": start_dt,
                "end": end_dt
            }
            self.mock_calendar.append(new_event)
            return f"Successfully scheduled '{title}' from {start_dt} to {end_dt}."
            
        except ValueError:
            return "Error: Invalid date format. Use 'YYYY-MM-DD HH:MM'."

    def get_upcoming_events(self):
        return sorted(self.mock_calendar, key=lambda x: x['start'])

if __name__ == "__main__":
    agent = MeetingSchedulerAgent()
    print(agent.schedule_meeting("Team Sync", "2024-07-10 10:00", 60))
    print(agent.schedule_meeting("1:1 with Manager", "2024-07-10 10:30", 30)) # Should conflict
    print(agent.schedule_meeting("Product Review", "2024-07-10 14:00", 45))
    
    print("\nUpcoming Events:")
    for e in agent.get_upcoming_events():
        print(f"{e['start']} - {e['title']}")
