import sqlite3

conn = sqlite3.connect("expenses.db")

users = conn.execute("SELECT * FROM users").fetchall()

for user in users:
    print(user)

conn.close()