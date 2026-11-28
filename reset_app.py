import sqlite3

conn = sqlite3.connect("budget.db")
c = conn.cursor()

# Clear users table
c.execute("DELETE FROM users")

# Clear transactions table
c.execute("DELETE FROM transactions")

conn.commit()
conn.close()

print("✅ All users and transactions deleted successfully.")