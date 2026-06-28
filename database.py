import sqlite3

# Create database
conn = sqlite3.connect('student_erp.db')

cursor = conn.cursor()

# ======================
# ADMIN TABLE
# ======================

cursor.execute('''
CREATE TABLE IF NOT EXISTS admin(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    password TEXT NOT NULL
)
''')

# ======================
# STUDENTS TABLE
# ======================

cursor.execute('''
CREATE TABLE IF NOT EXISTS students(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    department TEXT NOT NULL,
    year TEXT NOT NULL,
    email TEXT NOT NULL
)
''')

# ======================
# FACULTY TABLE
# ======================

cursor.execute('''
CREATE TABLE IF NOT EXISTS faculty(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    department TEXT NOT NULL,
    email TEXT NOT NULL
)
''')

# ======================
# ATTENDANCE TABLE
# ======================

cursor.execute('''
CREATE TABLE IF NOT EXISTS attendance(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    attendance_date TEXT,
    status TEXT
)
''')

# ======================
# MARKS TABLE
# ======================

cursor.execute('''
CREATE TABLE IF NOT EXISTS marks(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    subject TEXT,
    internal_mark INTEGER,
    external_mark INTEGER,
    total INTEGER,
    grade TEXT
)
''')

# ======================
# FEES TABLE
# ======================

cursor.execute('''
CREATE TABLE IF NOT EXISTS fees(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    total_fee INTEGER,
    paid_fee INTEGER,
    due_fee INTEGER,
    status TEXT
)
''')

# ======================
# HOSTEL TABLE
# ======================

cursor.execute('''
CREATE TABLE IF NOT EXISTS hostel(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    room_no TEXT,
    hostel_block TEXT,
    status TEXT
)
''')
# ======================
# LIBRARY TABLE
# ======================

cursor.execute('''
CREATE TABLE IF NOT EXISTS library(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    book_name TEXT,
    issue_date TEXT,
    return_date TEXT,
    status TEXT
)
''')

# ======================
# DEFAULT ADMIN
# ======================

cursor.execute(
    "SELECT * FROM admin WHERE username=?",
    ('admin',)
)

admin = cursor.fetchone()

if admin is None:
    cursor.execute(
        "INSERT INTO admin(username,password) VALUES(?,?)",
        ('admin', 'admin123')
    )

conn.commit()
conn.close()

print("================================")
print("ERP Database Created Successfully")
print("Username : admin")
print("Password : admin123")
print("================================")