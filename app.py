
from flask import Flask, render_template, request, jsonify, session
import sqlite3
import os
from datetime import datetime, timezone

app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "quizmaster-change-this-secret-key"
)

DATABASE = "quizmaster.db"


# --------------------------------------------------
# QUIZ QUESTIONS
# --------------------------------------------------

QUIZZES = {
    "python": [
        {
            "id": 1,
            "question": "What will be the output?\n\nx = [1, 2, 3]\ny = x\nx.append(4)\nprint(y)",
            "options": ["[1, 2, 3]", "[1, 2, 3, 4]", "[4]", "Error"],
            "answer": 1
        },
        {
            "id": 2,
            "question": "What will this code print?\n\ndef add(item, items=[]):\n    items.append(item)\n    return items\n\nprint(add(1))\nprint(add(2))",
            "options": ["[1] then [2]", "[1] then [1, 2]", "[1] then [2, 1]", "Error"],
            "answer": 1
        },
        {
            "id": 3,
            "question": "Which of the following cannot be used as a dictionary key in Python?",
            "options": ["Tuple", "String", "Integer", "List"],
            "answer": 3
        },
        {
            "id": 4,
            "question": "What is the output?\n\nx = [1, 2, 3]\ny = x[:]\ny[0] = 99\nprint(x)",
            "options": ["[99, 2, 3]", "[1, 2, 3]", "[99]", "Error"],
            "answer": 1
        },
        {
            "id": 5,
            "question": "What will be printed?\n\ndef test():\n    try:\n        return 10\n    finally:\n        return 20\n\nprint(test())",
            "options": ["10", "20", "None", "Error"],
            "answer": 1
        },
        {
            "id": 6,
            "question": "What is the output?\n\nnumbers = [1, 2, 3, 4, 5]\nresult = [n*n for n in numbers if n % 2 == 0]\nprint(result)",
            "options": ["[1, 9, 25]", "[4, 16]", "[2, 4]", "[1, 4, 9, 16, 25]"],
            "answer": 1
        },
        {
            "id": 7,
            "question": "What happens when a Python generator is completely consumed?",
            "options": [
                "It automatically resets",
                "It raises StopIteration when requested again",
                "It returns the first element again",
                "It becomes a list"
            ],
            "answer": 1
        },
        {
            "id": 8,
            "question": "What is the average-case time complexity of searching for a key in a Python dictionary?",
            "options": ["O(n)", "O(log n)", "O(1)", "O(n log n)"],
            "answer": 2
        },
        {
            "id": 9,
            "question": "What will be the output?\n\nx = [[1, 2], [3, 4]]\ny = x.copy()\ny[0][0] = 99\nprint(x[0][0])",
            "options": ["1", "99", "None", "Error"],
            "answer": 1
        },
        {
            "id": 10,
            "question": "Which Python syntax allows a function to accept an arbitrary number of positional arguments?",
            "options": ["**kwargs", "*args", "lambda", "yield"],
            "answer": 1
        }
    ],

    "general": [
        {
            "id": 1,
            "question": "A product's price is increased by 20% and then decreased by 20%. What is the net percentage change?",
            "options": ["No change", "4% decrease", "4% increase", "2% decrease"],
            "answer": 1
        },
        {
            "id": 2,
            "question": "A can complete a task in 12 days and B in 18 days. How many days will they take together?",
            "options": ["6 days", "7.2 days", "8 days", "9 days"],
            "answer": 1
        },
        {
            "id": 3,
            "question": "A train 180 metres long crosses a pole in 9 seconds. What is its speed in km/h?",
            "options": ["60", "72", "80", "90"],
            "answer": 1
        },
        {
            "id": 4,
            "question": "The average of 8 numbers is 24. If one number, 32, is removed, what is the new average?",
            "options": ["22", "22.86", "23", "21.5"],
            "answer": 1
        },
        {
            "id": 5,
            "question": "A bag contains 5 red and 3 blue balls. What is the probability of selecting two red balls consecutively without replacement?",
            "options": ["5/16", "5/14", "10/21", "1/2"],
            "answer": 1
        },
        {
            "id": 6,
            "question": "If the ratio of A:B is 3:5 and B:C is 10:7, what is A:B:C?",
            "options": ["3:10:7", "6:10:7", "3:5:7", "6:5:7"],
            "answer": 1
        },
        {
            "id": 7,
            "question": "Find the next number in the series: 3, 8, 15, 24, 35, ?",
            "options": ["46", "48", "50", "52"],
            "answer": 1
        },
        {
            "id": 8,
            "question": "A sum doubles itself in 8 years at simple interest. What is the annual rate of interest?",
            "options": ["10%", "12.5%", "15%", "8%"],
            "answer": 1
        },
        {
            "id": 9,
            "question": "A person travels 60 km at 30 km/h and returns at 60 km/h. What is the average speed for the entire journey?",
            "options": ["40 km/h", "45 km/h", "30 km/h", "50 km/h"],
            "answer": 0
        },
        {
            "id": 10,
            "question": "If 6 workers complete a job in 15 days, how many days will 10 workers take at the same efficiency?",
            "options": ["6 days", "9 days", "10 days", "12 days"],
            "answer": 1
        }
    ],

    "technology": [
        {
            "id": 1,
            "question": "What is the worst-case time complexity of binary search on a sorted array?",
            "options": ["O(n)", "O(log n)", "O(n log n)", "O(1)"],
            "answer": 1
        },
        {
            "id": 2,
            "question": "Which data structure is generally used by BFS to traverse a graph?",
            "options": ["Stack", "Queue", "Heap", "Binary Search Tree"],
            "answer": 1
        },
        {
            "id": 3,
            "question": "Which SQL query returns the second-highest distinct salary from an Employee table?",
            "options": [
                "SELECT MAX(salary) FROM Employee;",
                "SELECT MAX(salary) FROM Employee WHERE salary < (SELECT MAX(salary) FROM Employee);",
                "SELECT MIN(salary) FROM Employee;",
                "SELECT salary FROM Employee LIMIT 2;"
            ],
            "answer": 1
        },
        {
            "id": 4,
            "question": "Which ACID property ensures that a transaction is completed entirely or not at all?",
            "options": ["Consistency", "Isolation", "Atomicity", "Durability"],
            "answer": 2
        },
        {
            "id": 5,
            "question": "Which of the following is NOT one of the four necessary conditions for deadlock?",
            "options": ["Mutual exclusion", "Hold and wait", "Circular wait", "Process synchronization"],
            "answer": 3
        },
        {
            "id": 6,
            "question": "Which protocol provides reliable, connection-oriented data transmission?",
            "options": ["UDP", "IP", "TCP", "ARP"],
            "answer": 2
        },
        {
            "id": 7,
            "question": "What is a common disadvantage of using database indexes extensively?",
            "options": [
                "They make SELECT queries impossible",
                "They increase storage and can slow down INSERT, UPDATE and DELETE operations",
                "They remove primary keys",
                "They prevent database normalization"
            ],
            "answer": 1
        },
        {
            "id": 8,
            "question": "Which normal form primarily eliminates transitive dependencies of non-key attributes?",
            "options": ["1NF", "2NF", "3NF", "4NF"],
            "answer": 2
        },
        {
            "id": 9,
            "question": "Which data structure is most directly associated with managing recursive function calls?",
            "options": ["Queue", "Stack", "Graph", "Hash Table"],
            "answer": 1
        },
        {
            "id": 10,
            "question": "What is the average-case search complexity of a hash table, assuming a good hash function and controlled load factor?",
            "options": ["O(n)", "O(log n)", "O(1)", "O(n²)"],
            "answer": 2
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
