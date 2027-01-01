
from flask import Flask, render_template, request, jsonify, session
import sqlite3
import os
from datetime import datetime, timezone

app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "quizmaster-change-this-secret-key"
)

DATABASE = (
    "/tmp/quizmaster.db"
    if os.environ.get("VERCEL")
    else "quizmaster.db"
)

# --------------------------------------------------
# QUIZ QUESTIONS
# --------------------------------------------------


QUIZZES = {
    "python": [
        {
            "id": 1,
            "question": "What is the output of the following code? print(2 ** 3 ** 2)",
            "options": ["64", "512", "256", "36"],
            "answer": 1
        },
        {
            "id": 2,
            "question": "Which method removes and returns the last element from a Python list?",
            "options": ["remove()", "delete()", "pop()", "clear()"],
            "answer": 2
        },
        {
            "id": 3,
            "question": "What is the output of print([1, 2, 3][::-1])?",
            "options": ["[1, 2, 3]", "[3, 2, 1]", "[2, 1, 3]", "Error"],
            "answer": 1
        },
        {
            "id": 4,
            "question": "Which keyword is used to handle exceptions in Python?",
            "options": ["catch", "error", "except", "handle"],
            "answer": 2
        },
        {
            "id": 5,
            "question": "What is the output of len(set([1, 2, 2, 3, 3, 3]))?",
            "options": ["6", "3", "4", "2"],
            "answer": 1
        },
        {
            "id": 6,
            "question": "Which of the following is immutable in Python?",
            "options": ["List", "Dictionary", "Set", "Tuple"],
            "answer": 3
        },
        {
            "id": 7,
            "question": "What is the output of print(10 % 3 * 2)?",
            "options": ["2", "1", "4", "6"],
            "answer": 0
        },
        {
            "id": 8,
            "question": "What does the len() function return?",
            "options": [
                "Memory size",
                "Number of elements",
                "Data type",
                "Index of an element"
            ],
            "answer": 1
        },
        {
            "id": 9,
            "question": "Which concept allows a function to call itself?",
            "options": ["Iteration", "Inheritance", "Recursion", "Encapsulation"],
            "answer": 2
        },
        {
            "id": 10,
            "question": "What is the output of print(bool([]))?",
            "options": ["True", "False", "None", "Error"],
            "answer": 1
        }
    ],

    "general": [
        {
            "id": 1,
            "question": "A product costs ₹800 and is sold at a 15% profit. What is its selling price?",
            "options": ["₹900", "₹920", "₹940", "₹960"],
            "answer": 1
        },
        {
            "id": 2,
            "question": "The average of five numbers is 24. If one number is removed, the average of the remaining four is 20. What is the removed number?",
            "options": ["30", "36", "40", "44"],
            "answer": 2
        },
        {
            "id": 3,
            "question": "A can complete a task in 12 days and B in 6 days. How many days will they take together?",
            "options": ["3 days", "4 days", "5 days", "6 days"],
            "answer": 1
        },
        {
            "id": 4,
            "question": "Find the next number: 3, 8, 15, 24, 35, __",
            "options": ["42", "46", "48", "50"],
            "answer": 2
        },
        {
            "id": 5,
            "question": "The ratio of boys to girls is 3:2. If there are 40 students, how many are girls?",
            "options": ["12", "16", "20", "24"],
            "answer": 1
        },
        {
            "id": 6,
            "question": "A car travels 150 km in 3 hours. What is its average speed?",
            "options": ["40 km/h", "45 km/h", "50 km/h", "60 km/h"],
            "answer": 2
        },
        {
            "id": 7,
            "question": "A number is increased by 20% and becomes 240. What was the original number?",
            "options": ["180", "190", "200", "220"],
            "answer": 2
        },
        {
            "id": 8,
            "question": "What is the probability of getting an even number when a fair die is rolled?",
            "options": ["1/6", "1/3", "1/2", "2/3"],
            "answer": 2
        },
        {
            "id": 9,
            "question": "A train 120 metres long crosses a pole in 6 seconds. Find its speed.",
            "options": ["60 km/h", "72 km/h", "80 km/h", "90 km/h"],
            "answer": 1
        },
        {
            "id": 10,
            "question": "If 8 workers complete a task in 15 days, how many days will 12 workers take at the same rate?",
            "options": ["8 days", "10 days", "12 days", "15 days"],
            "answer": 1
        }
    ],

    "technology": [
        {
            "id": 1,
            "question": "Which OOP concept allows a class to acquire properties of another class?",
            "options": ["Polymorphism", "Inheritance", "Encapsulation", "Abstraction"],
            "answer": 1
        },
        {
            "id": 2,
            "question": "Which SQL command is used to retrieve data from a table?",
            "options": ["UPDATE", "INSERT", "SELECT", "DELETE"],
            "answer": 2
        },
        {
            "id": 3,
            "question": "Which normal form removes partial dependency?",
            "options": ["1NF", "2NF", "3NF", "BCNF"],
            "answer": 1
        },
        {
            "id": 4,
            "question": "Which data structure is used in Breadth-First Search?",
            "options": ["Stack", "Queue", "Tree", "Heap"],
            "answer": 1
        },
        {
            "id": 5,
            "question": "What is the time complexity of binary search?",
            "options": ["O(n)", "O(n²)", "O(log n)", "O(1)"],
            "answer": 2
        },
        {
            "id": 6,
            "question": "Which protocol is commonly used to securely access websites?",
            "options": ["HTTP", "FTP", "HTTPS", "SMTP"],
            "answer": 2
        },
        {
            "id": 7,
            "question": "Which SQL key uniquely identifies each record in a table?",
            "options": ["Foreign Key", "Primary Key", "Candidate Key", "Composite Key"],
            "answer": 1
        },
        {
            "id": 8,
            "question": "What is the main purpose of an operating system?",
            "options": [
                "Design websites",
                "Manage hardware and software resources",
                "Compile every program",
                "Store only user files"
            ],
            "answer": 1
        },
        {
            "id": 9,
            "question": "Which of the following is not an OOP principle?",
            "options": ["Inheritance", "Encapsulation", "Compilation", "Polymorphism"],
            "answer": 2
        },
        {
            "id": 10,
            "question": "What is a deadlock in an operating system?",
            "options": [
                "A program running faster",
                "Processes waiting indefinitely for resources",
                "A system shutting down normally",
                "A file being deleted"
            ],
            "answer": 1
        }
    ]
}


# --------------------------------------------------
# DATABASE
# --------------------------------------------------

def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_db()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS participants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            username TEXT NOT NULL COLLATE NOCASE UNIQUE,
            category TEXT,
            status TEXT NOT NULL DEFAULT 'started',
            score INTEGER DEFAULT 0,
            total INTEGER DEFAULT 0,
            percentage REAL DEFAULT 0,
            duration INTEGER DEFAULT 0,
            started_at TEXT NOT NULL,
            completed_at TEXT
        )
    """)

    connection.commit()
    connection.close()


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# --------------------------------------------------
# REGISTER PARTICIPANT
# --------------------------------------------------

@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()
    username = str(data.get("username", "")).strip()
    category = str(data.get("category", "")).lower().strip()

    if not name or not username:
        return jsonify({
            "success": False,
            "message": "Please enter your name and username."
        }), 400

    if category not in QUIZZES:
        return jsonify({
            "success": False,
            "message": "Please select a valid quiz topic first."
        }), 400

    if len(name) > 80 or len(username) > 30:
        return jsonify({
            "success": False,
            "message": "Name or username is too long."
        }), 400

    if not all(
        character.isalnum() or character in "_-"
        for character in username
    ):
        return jsonify({
            "success": False,
            "message": "Username can contain letters, numbers, _ and - only."
        }), 400

    connection = get_db()

    try:
        now = datetime.now(timezone.utc).isoformat()

        cursor = connection.execute("""
            INSERT INTO participants
            (name, username, category, status, started_at)
            VALUES (?, ?, ?, 'started', ?)
        """, (name, username, category, now))

        connection.commit()

        session.clear()
        session["participant_id"] = cursor.lastrowid
        session["username"] = username
        session["category"] = category

        return jsonify({
            "success": True,
            "message": "Registration successful.",
            "name": name,
            "username": username,
            "category": category
        })

    except sqlite3.IntegrityError:
        return jsonify({
            "success": False,
            "message": "This username has already been used. Please choose another."
        }), 409

    finally:
        connection.close()


# --------------------------------------------------
# GET QUIZ QUESTIONS
# --------------------------------------------------

@app.route("/api/quiz/<category>")
def get_quiz(category):

    participant_id = session.get("participant_id")
    registered_category = session.get("category")

    if not participant_id:
        return jsonify({
            "success": False,
            "message": "Please register before starting the quiz."
        }), 401

    category = category.lower().strip()

    if category not in QUIZZES:
        return jsonify({
            "success": False,
            "message": "Invalid quiz category."
        }), 404

    if category != registered_category:
        return jsonify({
            "success": False,
            "message": "This is not the topic selected during registration."
        }), 400

    connection = get_db()

    participant = connection.execute("""
        SELECT status, category
        FROM participants
        WHERE id = ?
    """, (participant_id,)).fetchone()

    connection.close()

    if not participant or participant["status"] != "started":
        return jsonify({
            "success": False,
            "message": "Your quiz attempt is no longer available."
        }), 403

    questions = []

    for question in QUIZZES[category]:
        questions.append({
            "id": question["id"],
            "question": question["question"],
            "options": question["options"]
        })

    return jsonify({
        "success": True,
        "category": category,
        "questions": questions
    })


# --------------------------------------------------
# SUBMIT QUIZ
# --------------------------------------------------

@app.route("/api/submit", methods=["POST"])
def submit_quiz():

    participant_id = session.get("participant_id")

    if not participant_id:
        return jsonify({
            "success": False,
            "message": "Please register before submitting."
        }), 401

    data = request.get_json(silent=True) or {}

    # Use submitted category, or the category saved at registration.
    category = str(
        data.get("category") or session.get("category", "")
    ).lower().strip()

    answers = data.get("answers")

    if category not in QUIZZES:
        return jsonify({
            "success": False,
            "message": "Invalid quiz category. Please restart the quiz."
        }), 400

    if not isinstance(answers, dict):
        return jsonify({
            "success": False,
            "message": "Invalid answer format. Please try again."
        }), 400

    connection = get_db()

    participant = connection.execute("""
        SELECT *
        FROM participants
        WHERE id = ?
    """, (participant_id,)).fetchone()

    if not participant or participant["status"] != "started":
        connection.close()

        return jsonify({
            "success": False,
            "message": "Your attempt has already been submitted or is unavailable."
        }), 403

    if participant["category"] and participant["category"] != category:
        connection.close()

        return jsonify({
            "success": False,
            "message": "Submitted topic does not match your registered topic."
        }), 400

    # Calculate score securely on the server.
    quiz_questions = QUIZZES[category]

    score = 0
    review = []

    for question in quiz_questions:

        question_id = str(question["id"])
        submitted_answer = answers.get(question_id)

        # Also accept integer-like answer values.
        if isinstance(submitted_answer, str):
            try:
                submitted_answer = int(submitted_answer)
            except ValueError:
                submitted_answer = None

        is_valid_answer = (
            type(submitted_answer) is int
            and 0 <= submitted_answer < len(question["options"])
        )

        is_correct = (
            is_valid_answer
            and submitted_answer == question["answer"]
        )

        if is_correct:
            score += 1

        review.append({
            "question": question["question"],
            "your_answer": (
                question["options"][submitted_answer]
                if is_valid_answer
                else "Not answered"
            ),
            "correct_answer": question["options"][question["answer"]],
            "is_correct": is_correct
        })

    total = len(quiz_questions)
    percentage = round((score / total) * 100, 2)

    now = datetime.now(timezone.utc)

    started = datetime.fromisoformat(participant["started_at"])

    duration = max(
        0,
        int((now - started).total_seconds())
    )

    cursor = connection.execute("""
        UPDATE participants
        SET category = ?,
            status = 'completed',
            score = ?,
            total = ?,
            percentage = ?,
            duration = ?,
            completed_at = ?
        WHERE id = ? AND status = 'started'
    """, (
        category,
        score,
        total,
        percentage,
        duration,
        now.isoformat(),
        participant_id
    ))

    connection.commit()

    if cursor.rowcount != 1:
        connection.close()

        return jsonify({
            "success": False,
            "message": "This attempt has already been submitted."
        }), 403

    participant_name = participant["name"]

    connection.close()

    return jsonify({
        "success": True,
        "name": participant_name,
        "score": score,
        "total": total,
        "percentage": percentage,
        "duration": duration,
        "review": review
    })


# --------------------------------------------------
# LEADERBOARD
# --------------------------------------------------

@app.route("/api/leaderboard")
def leaderboard():

    connection = get_db()

    rows = connection.execute("""
        SELECT name, username, category, score,
               total, percentage, duration
        FROM participants
        WHERE status = 'completed'
        ORDER BY score DESC, duration ASC, completed_at ASC
    """).fetchall()

    connection.close()

    results = []

    for position, row in enumerate(rows, start=1):

        results.append({
            "rank": position,
            "name": row["name"],
            "username": row["username"],
            "category": row["category"],
            "score": row["score"],
            "total": row["total"],
            "percentage": row["percentage"],
            "duration": row["duration"]
        })

    return jsonify({
        "success": True,
        "leaderboard": results
    })


# --------------------------------------------------
# START APPLICATION
# --------------------------------------------------

init_db()

if __name__ == "__main__":
    app.run(debug=True)
