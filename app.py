from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "erp_secret_key"


# ==========================
# HOME
# ==========================

@app.route('/')
def home():
    return render_template('login.html')


# ==========================
# LOGIN
# ==========================

@app.route('/login', methods=['POST'])
def login():

    username = request.form['username']
    password = request.form['password']

    conn = sqlite3.connect('student_erp.db')
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM admin WHERE username=? AND password=?",
        (username, password)
    )

    user = cursor.fetchone()

    conn.close()

    if user:
        session['admin'] = username
        return redirect('/dashboard')

    return "Invalid Username or Password"


# ==========================
# DASHBOARD
# ==========================

@app.route('/dashboard')
def dashboard():

    conn = sqlite3.connect('student_erp.db')
    cursor = conn.cursor()

    # Students
    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    # Faculty
    cursor.execute("SELECT COUNT(*) FROM faculty")
    total_faculty = cursor.fetchone()[0]

    # Attendance
    cursor.execute(
        "SELECT COUNT(*) FROM attendance WHERE status='Present'"
    )
    present = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM attendance"
    )
    total = cursor.fetchone()[0]

    attendance = 0

    if total != 0:
        attendance = round((present/total)*100)

    # Fees
    cursor.execute(
        "SELECT COUNT(*) FROM fees WHERE status='Pending'"
    )
    pending = cursor.fetchone()[0]

    # Hostel
    try:
        cursor.execute(
            "SELECT COUNT(*) FROM hostel"
        )
        hostel = cursor.fetchone()[0]
    except:
        hostel = 0

    # Library
    try:
        cursor.execute(
            "SELECT COUNT(*) FROM library"
        )
        library = cursor.fetchone()[0]
    except:
        library = 0

    conn.close()

    return render_template(
        'dashboard.html',
        total_students=total_students,
        faculty=total_faculty,
        attendance=attendance,
        pending=pending,
        hostel=hostel,
        library=library
    )


# ==========================
# STUDENT MANAGEMENT
# ==========================

@app.route('/students')
def students():

    if 'admin' not in session:
        return redirect('/')

    conn = sqlite3.connect('student_erp.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")
    data = cursor.fetchall()

    conn.close()

    return render_template(
        'students.html',
        students=data
    )


@app.route('/add_student', methods=['POST'])
def add_student():

    name = request.form['name']
    department = request.form['department']
    year = request.form['year']
    email = request.form['email']

    conn = sqlite3.connect('student_erp.db')
    cursor = conn.cursor()

    cursor.execute(
        '''
        INSERT INTO students
        (name,department,year,email)
        VALUES (?,?,?,?)
        ''',
        (name, department, year, email)
    )

    conn.commit()
    conn.close()

    return redirect('/students')


@app.route('/edit_student/<int:id>', methods=['GET','POST'])
def edit_student(id):

    conn = sqlite3.connect('student_erp.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if request.method == 'POST':

        name = request.form['name']
        department = request.form['department']
        year = request.form['year']
        email = request.form['email']

        cursor.execute("""
            UPDATE students
            SET name=?, department=?, year=?, email=?
            WHERE id=?
        """, (name, department, year, email, id))

        conn.commit()
        conn.close()

        return redirect('/students')

    cursor.execute(
        "SELECT * FROM students WHERE id=?",
        (id,)
    )

    student = cursor.fetchone()
    conn.close()

    return render_template(
        'edit_student.html',
        student=student
    )


@app.route('/delete_student/<int:id>')
def delete_student(id):

    if 'admin' not in session:
        return redirect('/')

    conn = sqlite3.connect('student_erp.db')
    cursor = conn.cursor()

    # Delete all records related to the student
    cursor.execute(
        "DELETE FROM attendance WHERE student_id=?",
        (id,)
    )

    cursor.execute(
        "DELETE FROM marks WHERE student_id=?",
        (id,)
    )

    cursor.execute(
        "DELETE FROM fees WHERE student_id=?",
        (id,)
    )

    cursor.execute(
        "DELETE FROM hostel WHERE student_id=?",
        (id,)
    )

    cursor.execute(
        "DELETE FROM library WHERE student_id=?",
        (id,)
    )

    # Finally delete the student
    cursor.execute(
        "DELETE FROM students WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/students')

# ==========================
# FACULTY MANAGEMENT
# ==========================

@app.route('/faculty')
def faculty():

    if 'admin' not in session:
        return redirect('/')

    conn = sqlite3.connect('student_erp.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM faculty")

    data = cursor.fetchall()

    conn.close()

    return render_template(
        'faculty.html',
        faculty=data
    )


@app.route('/add_faculty', methods=['POST'])
def add_faculty():

    name = request.form['name']
    department = request.form['department']
    email = request.form['email']

    conn = sqlite3.connect('student_erp.db')
    cursor = conn.cursor()

    cursor.execute(
        '''
        INSERT INTO faculty
        (name,department,email)
        VALUES (?,?,?)
        ''',
        (name, department, email)
    )

    conn.commit()
    conn.close()

    return redirect('/faculty')


@app.route('/edit_faculty/<int:id>', methods=['GET', 'POST'])
def edit_faculty(id):

    conn = sqlite3.connect('student_erp.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if request.method == 'POST':
        name = request.form['name']
        department = request.form['department']
        email = request.form['email']

        cursor.execute("""
            UPDATE faculty
            SET name=?, department=?, email=?
            WHERE id=?
        """, (name, department, email, id))

        conn.commit()
        conn.close()

        return redirect('/faculty')

    cursor.execute("SELECT * FROM faculty WHERE id=?", (id,))
    faculty = cursor.fetchone()

    conn.close()

    return render_template(
        'edit_faculty.html',
        faculty=faculty
    )

@app.route('/delete_faculty/<int:id>')
def delete_faculty(id):

    conn = sqlite3.connect('student_erp.db')
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM faculty WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/faculty')


# ==================================
# ATTENDANCE MANAGEMENT
# ==================================

@app.route('/attendance')
def attendance():

    if 'admin' not in session:
        return redirect('/')

    conn = sqlite3.connect('student_erp.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    cursor.execute("""
        SELECT attendance.id,
               students.name,
               attendance.attendance_date,
               attendance.status
        FROM attendance
        JOIN students
        ON attendance.student_id = students.id
    """)

    records = cursor.fetchall()

    conn.close()

    return render_template(
        'attendance.html',
        students=students,
        records=records
    )


@app.route('/add_attendance', methods=['POST'])
def add_attendance():

    student_id = request.form['student_id']
    attendance_date = request.form['attendance_date']
    status = request.form['status']

    conn = sqlite3.connect('student_erp.db')
    cursor = conn.cursor()

    cursor.execute(
        '''
        INSERT INTO attendance
        (student_id,attendance_date,status)
        VALUES (?,?,?)
        ''',
        (student_id, attendance_date, status)
    )

    conn.commit()
    conn.close()

    return redirect('/attendance')


@app.route('/delete_attendance/<int:id>')
def delete_attendance(id):

    conn = sqlite3.connect('student_erp.db')
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM attendance WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/attendance')
@app.route('/edit_attendance/<int:id>', methods=['GET','POST'])
def edit_attendance(id):

    conn = sqlite3.connect('student_erp.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if request.method == 'POST':

        date = request.form['date']
        status = request.form['status']

        cursor.execute("""
        UPDATE attendance
        SET date=?,
            status=?
        WHERE id=?
        """,
        (
            date,
            status,
            id
        ))

        conn.commit()
        conn.close()

        return redirect('/attendance')

    cursor.execute(
        "SELECT * FROM attendance WHERE id=?",
        (id,)
    )

    attendance = cursor.fetchone()

    conn.close()

    return render_template(
        'edit_attendance.html',
        attendance=attendance
    )


# ==================================
# MARKS MANAGEMENT
# ==================================

@app.route('/marks')
def marks():

    if 'admin' not in session:
        return redirect('/')

    conn = sqlite3.connect('student_erp.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    cursor.execute("""
        SELECT marks.id,
               students.name,
               marks.subject,
               marks.internal_mark,
               marks.external_mark,
               marks.total,
               marks.grade
        FROM marks
        JOIN students
        ON marks.student_id = students.id
    """)

    data = cursor.fetchall()

    conn.close()

    return render_template(
        'marks.html',
        students=students,
        marks=data
    )


@app.route('/add_marks', methods=['POST'])
def add_marks():

    student_id = request.form['student_id']
    subject = request.form['subject']

    internal = int(request.form['internal'])
    external = int(request.form['external'])

    total = internal + external

    if total >= 90:
        grade = 'A'
    elif total >= 80:
        grade = 'B'
    elif total >= 70:
        grade = 'C'
    elif total >= 60:
        grade = 'D'
    else:
        grade = 'F'

    conn = sqlite3.connect('student_erp.db')
    cursor = conn.cursor()

    cursor.execute(
        '''
        INSERT INTO marks
        (
            student_id,
            subject,
            internal_mark,
            external_mark,
            total,
            grade
        )
        VALUES (?,?,?,?,?,?)
        ''',
        (
            student_id,
            subject,
            internal,
            external,
            total,
            grade
        )
    )

    conn.commit()
    conn.close()

    return redirect('/marks')


@app.route('/delete_marks/<int:id>')
def delete_marks(id):

    conn = sqlite3.connect('student_erp.db')
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM marks WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/marks')

@app.route('/edit_marks/<int:id>', methods=['GET','POST'])
def edit_marks(id):

    conn = sqlite3.connect('student_erp.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if request.method == 'POST':

        subject = request.form['subject']
        internal = int(request.form['internal'])
        external = int(request.form['external'])

        total = internal + external

        if total >= 90:
            grade = 'A'
        elif total >= 75:
            grade = 'B'
        elif total >= 50:
            grade = 'C'
        else:
            grade = 'F'

        cursor.execute("""
        UPDATE marks
        SET subject=?,
            internal_mark=?,
            external_mark=?,
            total=?,
            grade=?
        WHERE id=?
        """,
        (
            subject,
            internal,
            external,
            total,
            grade,
            id
        ))

        conn.commit()
        conn.close()

        return redirect('/marks')

    cursor.execute(
        "SELECT * FROM marks WHERE id=?",
        (id,)
    )

    mark = cursor.fetchone()

    conn.close()

    return render_template(
        'edit_marks.html',
        mark=mark
    )

# ==================================
# FEES MANAGEMENT
# ==================================

@app.route('/fees')
def fees():

    if 'admin' not in session:
        return redirect('/')

    conn = sqlite3.connect('student_erp.db')
    cursor = conn.cursor()

    # Students
    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    # Fee records
    cursor.execute("""
        SELECT
            fees.id,
            students.name,
            fees.total_fee,
            fees.paid_fee,
            fees.due_fee,
            fees.status
        FROM fees
        JOIN students
        ON fees.student_id = students.id
    """)

    fees_data = cursor.fetchall()

    conn.close()

    return render_template(
        'fees.html',
        students=students,
        fees=fees_data
    )


# ADD FEES
@app.route('/add_fee', methods=['POST'])
def add_fee():

    student_id = request.form['student_id']

    total_fee = int(request.form['amount'])
    paid_fee = int(request.form['paid'])

    due_fee = total_fee - paid_fee

    if due_fee == 0:
        status = "Paid"
    else:
        status = "Pending"

    conn = sqlite3.connect('student_erp.db')
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO fees(
            student_id,
            total_fee,
            paid_fee,
            due_fee,
            status
        )
        VALUES(?,?,?,?,?)
    """,
    (
        student_id,
        total_fee,
        paid_fee,
        due_fee,
        status
    ))

    conn.commit()
    conn.close()

    return redirect('/fees')


# DELETE FEES
@app.route('/delete_fee/<int:id>')
def delete_fee(id):

    conn = sqlite3.connect('student_erp.db')
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM fees WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/fees')


# EDIT FEES
@app.route('/edit_fee/<int:id>', methods=['GET', 'POST'])
def edit_fee(id):

    conn = sqlite3.connect('student_erp.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if request.method == 'POST':

        total_fee = int(request.form['amount'])
        paid_fee = int(request.form['paid'])

        due_fee = total_fee - paid_fee

        if due_fee == 0:
            status = "Paid"
        else:
            status = "Pending"

        cursor.execute("""
            UPDATE fees
            SET total_fee=?,
                paid_fee=?,
                due_fee=?,
                status=?
            WHERE id=?
        """,
        (
            total_fee,
            paid_fee,
            due_fee,
            status,
            id
        ))

        conn.commit()
        conn.close()

        return redirect('/fees')

    cursor.execute(
        "SELECT * FROM fees WHERE id=?",
        (id,)
    )

    fee = cursor.fetchone()

    conn.close()

    return render_template(
        'edit_fees.html',
        fee=fee
    )
# ==================================
# HOSTEL MANAGEMENT
# ==================================

@app.route('/hostel')
def hostel():

    conn = sqlite3.connect('student_erp.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    cursor.execute("""
        SELECT hostel.id,
               students.name,
               hostel.room_no,
               hostel.hostel_block,
               hostel.status
        FROM hostel
        JOIN students
        ON hostel.student_id = students.id
    """)

    data = cursor.fetchall()

    conn.close()

    return render_template(
        'hostel.html',
        students=students,
        hostel=data
    )


@app.route('/add_hostel', methods=['POST'])
def add_hostel():

    student_id = request.form['student_id']
    room_no = request.form['room_no']
    hostel_block = request.form['hostel_block']
    status = request.form['status']

    conn = sqlite3.connect('student_erp.db')
    cursor = conn.cursor()

    cursor.execute(
        '''
        INSERT INTO hostel(
            student_id,
            room_no,
            hostel_block,
            status
        )
        VALUES(?,?,?,?)
        ''',
        (
            student_id,
            room_no,
            hostel_block,
            status
        )
    )

    conn.commit()
    conn.close()

    return redirect('/hostel')


@app.route('/delete_hostel/<int:id>')
def delete_hostel(id):

    conn = sqlite3.connect('student_erp.db')
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM hostel WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/hostel')

@app.route('/edit_hostel/<int:id>', methods=['GET','POST'])
def edit_hostel(id):

    conn = sqlite3.connect('student_erp.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if request.method == 'POST':

        room_no = request.form['room_no']
        hostel_block = request.form['hostel_block']
        status = request.form['status']

        cursor.execute("""
        UPDATE hostel
        SET room_no=?,
            hostel_block=?,
            status=?
        WHERE id=?
        """,
        (
            room_no,
            hostel_block,
            status,
            id
        ))

        conn.commit()
        conn.close()

        return redirect('/hostel')

    cursor.execute(
        "SELECT * FROM hostel WHERE id=?",
        (id,)
    )

    hostel = cursor.fetchone()

    conn.close()

    return render_template(
        'edit_hostel.html',
        hostel=hostel
    )
# ==================================
# LIBRARY MANAGEMENT
# ==================================

@app.route('/library')
def library():

    conn = sqlite3.connect('student_erp.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    cursor.execute("""
        SELECT library.id,
               students.name,
               library.book_name,
               library.issue_date,
               library.return_date,
               library.status
        FROM library
        JOIN students
        ON library.student_id = students.id
    """)

    data = cursor.fetchall()

    conn.close()

    return render_template(
        'library.html',
        students=students,
        library=data
    )


@app.route('/add_book', methods=['POST'])
def add_book():

    student_id = request.form['student_id']
    book = request.form['book']
    issue = request.form['issue']
    ret = request.form['return']

    status = "Issued"

    conn = sqlite3.connect('student_erp.db')
    cursor = conn.cursor()

    cursor.execute(
        '''
        INSERT INTO library(
            student_id,
            book_name,
            issue_date,
            return_date,
            status
        )
        VALUES(?,?,?,?,?)
        ''',
        (
            student_id,
            book,
            issue,
            ret,
            status
        )
    )

    conn.commit()
    conn.close()

    return redirect('/library')


@app.route('/delete_book/<int:id>')
def delete_book(id):

    conn = sqlite3.connect('student_erp.db')
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM library WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/library')
@app.route('/edit_library/<int:id>', methods=['GET','POST'])
def edit_library(id):

    conn = sqlite3.connect('student_erp.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if request.method == 'POST':

        book_name = request.form['book_name']
        issue_date = request.form['issue_date']
        return_date = request.form['return_date']

        cursor.execute("""
        UPDATE library
        SET book_name=?,
            issue_date=?,
            return_date=?
        WHERE id=?
        """,
        (
            book_name,
            issue_date,
            return_date,
            id
        ))

        conn.commit()
        conn.close()

        return redirect('/library')

    cursor.execute(
        "SELECT * FROM library WHERE id=?",
        (id,)
    )

    book = cursor.fetchone()

    conn.close()

    return render_template(
        'edit_library.html',
        book=book
    )
# ==================================
# REPORTS
# ==================================

@app.route('/reports')
def reports():

    conn = sqlite3.connect('student_erp.db')
    cursor = conn.cursor()

    # Total Students
    cursor.execute(
        "SELECT COUNT(*) FROM students"
    )
    total_students = cursor.fetchone()[0]

    # Total Faculty
    cursor.execute(
        "SELECT COUNT(*) FROM faculty"
    )
    total_faculty = cursor.fetchone()[0]

    # Total Attendance Records
    cursor.execute(
        "SELECT COUNT(*) FROM attendance"
    )
    attendance = cursor.fetchone()[0]

    # Total Marks Records
    cursor.execute(
        "SELECT COUNT(*) FROM marks"
    )
    marks = cursor.fetchone()[0]

    # Pending Fees
    cursor.execute(
        "SELECT COUNT(*) FROM fees WHERE status='Pending'"
    )
    pending_fees = cursor.fetchone()[0]

    # Hostel Students
    cursor.execute(
        "SELECT COUNT(*) FROM hostel"
    )
    hostel = cursor.fetchone()[0]

    # Library Books
    cursor.execute(
        "SELECT COUNT(*) FROM library"
    )
    library = cursor.fetchone()[0]

    conn.close()

    return render_template(
        'reports.html',
        students=total_students,
        faculty=total_faculty,
        attendance=attendance,
        marks=marks,
        pending=pending_fees,
        hostel=hostel,
        library=library
    )

# ==========================
# LOGOUT
# ==========================

@app.route('/logout')
def logout():

    session.clear()

    return redirect('/')


# ==========================
# RUN
# ==========================

if __name__ == "__main__":
    app.run(debug=True)