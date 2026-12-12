import sqlite3

# connect to database
conn = sqlite3.connect('users.db')

# create cursor
cursor = conn.cursor()

# get all users data
cursor.execute("SELECT * FROM users")

rows = cursor.fetchall()

print("==== USERS TABLE DATA ====\n")

for row in rows:
    print(row)

# close connection
conn.close()