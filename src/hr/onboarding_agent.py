from src.core.database import get_connection
import json

class EmployeeOnboardingAgent:
    """
    Guides new hires through onboarding steps and tracks progress in the DB.
    """
    STEPS = [
        "Sign Contract",
        "Submit ID Documents",
        "Complete IT setup",
        "Attend Orientation",
        "Meet the Team"
    ]

    def __init__(self, employee_name: str):
        self.employee_name = employee_name
        self._ensure_record_exists()

    def _ensure_record_exists(self):
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM onboarding_progress WHERE employee_name = ?", (self.employee_name,))
            if not cursor.fetchone():
                cursor.execute(
                    "INSERT INTO onboarding_progress (employee_name, current_step, completed_steps) VALUES (?, ?, ?)",
                    (self.employee_name, 1, json.dumps([]))
                )
            conn.commit()

    def get_status(self):
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT current_step, completed_steps, status FROM onboarding_progress WHERE employee_name = ?", (self.employee_name,))
            row = cursor.fetchone()
            return {
                "name": self.employee_name,
                "current_step_id": row[0],
                "current_step_name": self.STEPS[row[0]-1] if row[0] <= len(self.STEPS) else "Completed",
                "completed": json.loads(row[1]),
                "status": row[2]
            }

    def complete_current_step(self):
        status = self.get_status()
        if status["current_step_id"] > len(self.STEPS):
            return "Already completed all steps!"

        step_name = self.STEPS[status["current_step_id"]-1]
        completed = status["completed"]
        completed.append(step_name)
        
        new_step = status["current_step_id"] + 1
        new_status = "completed" if new_step > len(self.STEPS) else "in_progress"

        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE onboarding_progress SET current_step = ?, completed_steps = ?, status = ? WHERE employee_name = ?",
                (new_step, json.dumps(completed), new_status, self.employee_name)
            )
            conn.commit()
        
        return f"Step '{step_name}' completed. Next step: {self.STEPS[new_step-1] if new_step <= len(self.STEPS) else 'None'}"

if __name__ == "__main__":
    # Ensure DB is init
    from src.core.database import init_db
    init_db()
    
    agent = EmployeeOnboardingAgent("John Doe")
    print(agent.get_status())
    print(agent.complete_current_step())
    print(agent.get_status())
