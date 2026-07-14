from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "cms123"

# ---------------- DATABASE ----------------

def init_db():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT,
        role TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS students(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        roll TEXT,
        name TEXT,
        department TEXT,
        semester TEXT
    )
    """)

    cur.execute("SELECT * FROM users")

    if len(cur.fetchall()) == 0:
        cur.execute("INSERT INTO users(username,password,role) VALUES('admin','admin123','admin')")
        cur.execute("INSERT INTO users(username,password,role) VALUES('faculty','faculty123','faculty')")
        cur.execute("INSERT INTO users(username,password,role) VALUES('student','student123','student')")

    conn.commit()
    conn.close()


init_db()


# ---------------- LOGIN ----------------

@app.route("/")
def home():
    return render_template("login.html")


@app.route("/login", methods=["POST"])
def login():

    username = request.form["username"]
    password = request.form["password"]

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username, password)
    )

    user = cur.fetchone()
    conn.close()

    if user:

        session["role"] = user[3]

        if user[3] == "admin":
            return redirect("/admin")

        elif user[3] == "faculty":
            return redirect("/faculty")

        else:
            return redirect("/student")

    return "Invalid Username or Password"


# ---------------- ADMIN ----------------

@app.route("/admin")
def admin():

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("SELECT * FROM students")
    students = cur.fetchall()

    conn.close()

    return render_template(
        "admin_dashboard.html",
        students=students
    )


@app.route("/add_student", methods=["POST"])
def add_student():

    roll = request.form["roll"]
    name = request.form["name"]
    department = request.form["department"]
    semester = request.form["semester"]

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO students(roll,name,department,semester) VALUES(?,?,?,?)",
        (roll, name, department, semester)
    )

    conn.commit()
    conn.close()

    return redirect("/admin")


@app.route("/delete/<int:id>")
def delete(id):

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("DELETE FROM students WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect("/admin")


# ---------------- FACULTY ----------------

@app.route("/faculty")
def faculty():
    return render_template("faculty.html")


# ---------------- STUDENT ----------------

@app.route("/student")
def student():
    return render_template("student.html")


@app.route("/attendance")
def attendance():
    return render_template("attendance.html")


@app.route("/marks")
def marks():
    return render_template("marks.html")


@app.route("/timetable")
def timetable():
    return render_template("timetable.html")


# ---------------- LOGOUT ----------------

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ---------------- RUN ----------------


@app.route("/students")
def students():

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("SELECT * FROM students")

    students = cur.fetchall()

    conn.close()

    return render_template(
        "students.html",
        students=students
    )

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)

    @app.route('/add_timetable', methods=['GET', 'POST'])
    def add_timetable():

     if request.method == 'POST':

        day = request.form['day']
        time = request.form['time']
        subject = request.form['subject']
        faculty = request.form['faculty']
        room = request.form['room']

        conn = sqlite3.connect('database.db')
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO timetable(day, time, subject, faculty, room)
            VALUES (?,?,?,?,?)
        """, (day, time, subject, faculty, room))

        conn.commit()
        conn.close()

        return redirect('/timetable')

     return render_template('add_timetable.html')