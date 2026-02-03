from flask import Flask, render_template, request, redirect, session
import os

from database import init_db, get_connection
from pdf_splitter import extract_chapters
from quiz_generator import generate_mcqs, parse_mcqs
from dqn_engine import recommend_next
from studyplanner import generate_study_plan

# =====================================================
# FLASK SETUP
# =====================================================
app = Flask(__name__)
app.secret_key = "capstone_final_key"

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize Database
init_db()

# =====================================================
# HOME
# =====================================================
@app.route("/")
def home():
    return redirect("/login")

# =====================================================
# REGISTER
# =====================================================
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        u = request.form["username"]
        p = request.form["password"]
        cp = request.form["confirm_password"]

        if p != cp:
            return "<h3 style='color:red;'>Passwords do not match!</h3>"

        conn = get_connection()
        cur = conn.cursor()

        try:
            cur.execute(
                "INSERT INTO students(username,password,role) VALUES(?,?,?)",
                (u, p, "student")
            )
            conn.commit()
        except:
            return "<h3 style='color:red;'>Username already exists!</h3>"

        conn.close()
        return redirect("/login")

    return render_template("register.html")

# =====================================================
# LOGIN
# =====================================================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = request.form["username"]
        p = request.form["password"]

        conn = get_connection()
        cur = conn.cursor()

        cur.execute(
            "SELECT role FROM students WHERE username=? AND password=?",
            (u, p)
        )
        user = cur.fetchone()
        conn.close()

        if user:
            session["user"] = u
            session["role"] = user[0]
            return redirect("/dashboard")

        return "<h3 style='color:red;'>Invalid Login!</h3>"

    return render_template("login.html")

# =====================================================
# DASHBOARD
# =====================================================
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")

    return render_template("dashboard.html", user=session["user"])

# =====================================================
# UPLOAD TEXTBOOK
# =====================================================
@app.route("/upload", methods=["GET", "POST"])
def upload():
    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":
        file = request.files["file"]

        filepath = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filepath)

        chapters = extract_chapters(filepath)

        conn = get_connection()
        cur = conn.cursor()

        # Delete old quizzes
        cur.execute(
            "DELETE FROM quiz_questions WHERE username=?",
            (session["user"],)
        )

        # Generate quiz per chapter
        for chap, text in chapters:
            raw_quiz = generate_mcqs(text, num_q=10)
            parsed_questions = parse_mcqs(raw_quiz)

            for q in parsed_questions:
                cur.execute("""
                    INSERT INTO quiz_questions
                    (username, chapter, question, optionA, optionB, optionC, optionD, answer)
                    VALUES (?,?,?,?,?,?,?,?)
                """, (session["user"], chap, *q))

        conn.commit()
        conn.close()

        return redirect("/chapters")

    return render_template("upload.html")

# =====================================================
# CHAPTER LIST
# =====================================================
@app.route("/chapters")
def chapters():
    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT DISTINCT chapter FROM quiz_questions
        WHERE username=?
    """, (session["user"],))

    chapters = [c[0] for c in cur.fetchall()]
    conn.close()

    return render_template("chapters.html", chapters=chapters)

# =====================================================
# QUIZ PAGE
# =====================================================
@app.route("/quiz/<chapter>", methods=["GET", "POST"])
def quiz(chapter):
    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT question, optionA, optionB, optionC, optionD, answer
        FROM quiz_questions
        WHERE username=? AND chapter=?
    """, (session["user"], chapter))

    questions = cur.fetchall()
    conn.close()

    # Submit Quiz
    if request.method == "POST":
        score = 0
        total = len(questions)

        for i, q in enumerate(questions):
            correct = q[5]
            chosen = request.form.get(f"q{i+1}")

            if chosen == correct:
                score += 1

        # Save Score
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO scores(username, chapter, score)
            VALUES(?,?,?)
        """, (session["user"], chapter, score))

        conn.commit()
        conn.close()

        next_topic = recommend_next(score)

        return render_template(
            "result.html",
            score=score,
            total=total,
            next_topic=next_topic
        )

    # Display Quiz Questions
    formatted = [(q[0], q[1], q[2], q[3], q[4]) for q in questions]

    return render_template("quiz.html", chapter=chapter, questions=formatted)

# =====================================================
# STUDY PLAN
# =====================================================
@app.route("/studyplan")
def studyplan():
    plan = session.get("studyplan")

    if not plan:
        plan = [
            ("Day 1", "Upload textbook first"),
            ("Day 2", "AI will generate plan"),
            ("Day 3", "After upload"),
            ("Day 4", "------"),
            ("Day 5", "------"),
            ("Day 6", "------"),
            ("Day 7", "------")
        ]

    return render_template("study_plan.html", plan=plan)


# =====================================================
# ANALYTICS
# =====================================================
@app.route("/analytics")
def analytics():
    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT score FROM scores
        WHERE username=?
    """, (session["user"],))

    scores = [s[0] for s in cur.fetchall()]
    conn.close()

    return render_template("analytics.html", scores=scores)
    
@app.route("/history")
def history():
    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT chapter, score FROM scores
        WHERE username=?
    """, (session["user"],))

    history = cur.fetchall()
    conn.close()

    return render_template("history.html", history=history)

# =====================================================
# ADMIN PANEL
# =====================================================
@app.route("/admin")
def admin():
    if session.get("role") != "admin":
        return "<h3 style='color:red;'>Access Denied!</h3>"

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT username, role FROM students")
    users = cur.fetchall()
    conn.close()

    return render_template("admin.html", users=users)

# =====================================================
# LOGOUT
# =====================================================
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# =====================================================
# RUN APP
# =====================================================
if __name__ == "__main__":
    app.run(debug=False)
