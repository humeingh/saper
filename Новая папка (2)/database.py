import sqlite3


class Database:
    def __init__(self, db_name="app_data.db"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_table()

    def create_table(self):
        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                done INTEGER DEFAULT 0
            )
            """
        )
        self.conn.commit()

    def get_tasks(self):
        self.cursor.execute("SELECT id, content, done FROM tasks ORDER BY id DESC")
        return self.cursor.fetchall()

    def add_task(self, content):
        if content.strip():
            self.cursor.execute(
                "INSERT INTO tasks (content, done) VALUES (?, 0)", (content.strip(),)
            )
            self.conn.commit()

    def toggle_task(self, task_id, current_done):
        new_done = 0 if current_done else 1
        self.cursor.execute("UPDATE tasks SET done = ? WHERE id = ?", (new_done, task_id))
        self.conn.commit()

    def delete_task(self, task_id):
        self.cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        self.conn.commit()
