from src.core.database import get_connection

class TaskManagerAgent:
    """
    Tracks tasks, sends reminders (simulated), and manages status.
    """
    def __init__(self):
        pass

    def add_task(self, title: str, description: str = "", due_date: str = None, priority: int = 1):
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO tasks (title, description, due_date, priority) VALUES (?, ?, ?, ?)",
                (title, description, due_date, priority)
            )
            conn.commit()
            return f"Task '{title}' added successfully."

    def list_tasks(self, status: str = None):
        with get_connection() as conn:
            cursor = conn.cursor()
            if status:
                cursor.execute("SELECT id, title, status, due_date, priority FROM tasks WHERE status = ? ORDER BY priority DESC", (status,))
            else:
                cursor.execute("SELECT id, title, status, due_date, priority FROM tasks ORDER BY priority DESC")
            return cursor.fetchall()

    def update_status(self, task_id: int, new_status: str):
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE tasks SET status = ? WHERE id = ?", (new_status, task_id))
            conn.commit()
            return f"Task {task_id} updated to {new_status}."

    def get_reminders(self):
        """Simulate sending reminders for urgent tasks."""
        tasks = self.list_tasks(status='pending')
        urgent = [t for t in tasks if t[4] >= 3] # Priority 3 or higher
        reminders = [f"REMINDER: Task '{t[1]}' is high priority!" for t in urgent]
        return reminders

if __name__ == "__main__":
    agent = TaskManagerAgent()
    print(agent.add_task("Prepare Quarterly Report", "Financials for Q2", "2024-07-15", 3))
    print(agent.add_task("Buy Coffee", "For the office", priority=1))
    
    print("\nAll Tasks:")
    for t in agent.list_tasks():
        print(t)
        
    print("\nReminders:")
    for r in agent.get_reminders():
        print(r)
