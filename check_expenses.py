from database import get_db_connection

conn = get_db_connection()

expenses = conn.execute(
    "SELECT * FROM transactions"
).fetchall()

print("Saved Expenses:")

for expense in expenses:
    print(tuple(expense))

conn.close()
