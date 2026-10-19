# This code used after you run  python -m src.workflows.graph on the AgenticAIgroup folder
# This code checks if the file is saved in database after human approval
import sqlite3

connection = sqlite3.connect("campus_memory.db")

cursor = connection.execute(
    """
    SELECT memory_id, category, status, text
    FROM memories
    WHERE user_id = ?
    """,
    ("student_01",)
)

for row in cursor.fetchall():
    print(row)

connection.close()