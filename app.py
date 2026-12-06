import sqlite3
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
DB_NAME = "quiz.db"


def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            difficulty TEXT NOT NULL CHECK(difficulty IN ('easy', 'hard')),
            question_text TEXT NOT NULL,
            option_a TEXT NOT NULL,
            option_b TEXT NOT NULL,
            option_c TEXT NOT NULL,
            option_d TEXT NOT NULL,
            correct_option TEXT NOT NULL CHECK(correct_option IN ('A', 'B', 'C', 'D'))
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            score INTEGER NOT NULL,
            total INTEGER NOT NULL,
            passed INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cur.execute("SELECT COUNT(*) AS cnt FROM questions")
    if cur.fetchone()["cnt"] == 0:
        questions_data = [
            # ---------------- SCIENCE - EASY (5) ----------------
            ("Science", "easy", "What planet is known as the Red Planet?", "Venus", "Mars", "Jupiter", "Saturn", "B"),
            ("Science", "easy", "What gas do plants absorb for photosynthesis?", "Oxygen", "Nitrogen", "Carbon Dioxide", "Hydrogen", "C"),
            ("Science", "easy", "What is the boiling point of pure water at sea level?", "50°C", "90°C", "100°C", "120°C", "C"),
            ("Science", "easy", "How many bones are in an adult human body (approx.)?", "106", "206", "306", "156", "B"),
            ("Science", "easy", "Which organ pumps blood through the human body?", "Lungs", "Brain", "Heart", "Liver", "C"),

            # ---------------- SCIENCE - HARD (5) ----------------
            ("Science", "hard", "Which subatomic particle has a negative charge?", "Proton", "Neutron", "Electron", "Positron", "C"),
            ("Science", "hard", "Which cell organelle is known as the powerhouse of the cell?", "Ribosome", "Mitochondria", "Golgi apparatus", "Lysosome", "B"),
            ("Science", "hard", "Which law states that pressure is inversely proportional to volume at constant temperature?", "Charles's Law", "Boyle's Law", "Newton's First Law", "Ohm's Law", "B"),
            ("Science", "hard", "What is the chemical symbol for potassium?", "P", "Po", "K", "Pt", "C"),
            ("Science", "hard", "Which type of bond involves sharing electron pairs between atoms?", "Ionic bond", "Covalent bond", "Metallic bond", "Hydrogen bond", "B"),

            # ---------------- ENGLISH - EASY (5) ----------------
            ("English", "easy", "Choose the synonym of 'Happy':", "Sad", "Joyful", "Angry", "Tired", "B"),
            ("English", "easy", "Which word is a noun?", "Quickly", "Run", "Book", "Bright", "C"),
            ("English", "easy", "What is the past tense of 'Go'?", "Goes", "Going", "Went", "Gone", "C"),
            ("English", "easy", "Choose the antonym of 'Hot':", "Warm", "Cold", "Boil", "Sunny", "B"),
            ("English", "easy", "Which article fits best before 'apple'?", "a", "an", "the", "no article", "B"),

            # ---------------- ENGLISH - HARD (5) ----------------
            ("English", "hard", "What does the idiom 'Bite the bullet' mean?", "Eat fast", "Face a difficult situation bravely", "Avoid responsibility", "Speak softly", "B"),
            ("English", "hard", "Which spelling is correct?", "Accommodate", "Acommodate", "Accomodate", "Acomodate", "A"),
            ("English", "hard", "Identify the figure of speech: 'The wind whispered through the trees.'", "Simile", "Personification", "Hyperbole", "Oxymoron", "B"),
            ("English", "hard", "Choose the word closest in meaning to 'Ephemeral':", "Permanent", "Short-lived", "Heavy", "Ancient", "B"),
            ("English", "hard", "Which part of speech is the word 'ALTHOUGH'?", "Preposition", "Conjunction", "Interjection", "Adjective", "B"),

            # ---------------- GEOGRAPHY - EASY (5) ----------------
            ("Geography", "easy", "What is the largest ocean on Earth?", "Atlantic Ocean", "Indian Ocean", "Arctic Ocean", "Pacific Ocean", "D"),
            ("Geography", "easy", "Which continent is Egypt located in?", "Asia", "Europe", "Africa", "South America", "C"),
            ("Geography", "easy", "What is the capital city of Japan?", "Seoul", "Beijing", "Tokyo", "Bangkok", "C"),
            ("Geography", "easy", "Which line divides the Earth into Northern and Southern hemispheres?", "Prime Meridian", "Equator", "Tropic of Cancer", "Arctic Circle", "B"),
            ("Geography", "easy", "Mount Everest is part of which mountain range?", "Andes", "Rockies", "Himalayas", "Alps", "C"),

            # ---------------- GEOGRAPHY - HARD (5) ----------------
            ("Geography", "hard", "Which strait separates Asia from North America?", "Strait of Gibraltar", "Bering Strait", "Strait of Malacca", "Bosporus Strait", "B"),
            ("Geography", "hard", "Which country has the largest number of natural lakes?", "Canada", "Russia", "Brazil", "Norway", "A"),
            ("Geography", "hard", "What is the smallest independent country in the world by area?", "Monaco", "San Marino", "Vatican City", "Liechtenstein", "C"),
            ("Geography", "hard", "Which desert is the largest hot desert in the world?", "Gobi Desert", "Kalahari Desert", "Sahara Desert", "Atacama Desert", "C"),
            ("Geography", "hard", "Which river flows through the most countries?", "Nile", "Amazon", "Danube", "Mekong", "C"),

            # ---------------- GENERAL KNOWLEDGE - EASY (5) ----------------
            ("General Knowledge", "easy", "How many days are in a leap year?", "364", "365", "366", "367", "C"),
            ("General Knowledge", "easy", "How many colors are in a standard rainbow?", "5", "6", "7", "8", "C"),
            ("General Knowledge", "easy", "How many sides does a triangle have?", "2", "3", "4", "5", "B"),
            ("General Knowledge", "easy", "What color do you get by mixing red and white?", "Purple", "Pink", "Orange", "Brown", "B"),
            ("General Knowledge", "easy", "How many hours are in a day?", "12", "18", "24", "36", "C"),

            # ---------------- GENERAL KNOWLEDGE - HARD (5) ----------------
            ("General Knowledge", "hard", "In which year did humans first land on the Moon?", "1965", "1969", "1971", "1973", "B"),
            ("General Knowledge", "hard", "Which chemical element has the symbol 'Au'?", "Silver", "Argon", "Gold", "Aluminum", "C"),
            ("General Knowledge", "hard", "Which is generally recognized as the longest river in the world?", "Amazon", "Nile", "Yangtze", "Mississippi", "B"),
            ("General Knowledge", "hard", "Who wrote the play 'Romeo and Juliet'?", "Charles Dickens", "William Shakespeare", "Jane Austen", "Mark Twain", "B"),
            ("General Knowledge", "hard", "What is the capital city of Canada?", "Toronto", "Vancouver", "Ottawa", "Montreal", "C"),
        ]

        cur.executemany("""
            INSERT INTO questions (
                category, difficulty, question_text,
                option_a, option_b, option_c, option_d, correct_option
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, questions_data)

    conn.commit()
    conn.close()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/health")
def health():
    try:
        conn = get_db_connection()
        count = conn.execute("SELECT COUNT(*) AS cnt FROM questions").fetchone()["cnt"]
        conn.close()
        return jsonify({"status": "connected", "questions_in_db": count})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route("/api/questions")
def get_questions():
    category = request.args.get("category", "Science")
    difficulty = request.args.get("difficulty", "easy").lower()
    if difficulty not in ("easy", "hard"):
        difficulty = "easy"

    conn = get_db_connection()
    rows = conn.execute("""
        SELECT id, category, difficulty, question_text, option_a, option_b, option_c, option_d
        FROM questions
        WHERE category = ? AND difficulty = ?
        ORDER BY id ASC
    """, (category, difficulty)).fetchall()
    conn.close()

    return jsonify({
        "questions": [
            {
                "id": r["id"],
                "category": r["category"],
                "difficulty": r["difficulty"],
                "question": r["question_text"],
                "options": {
                    "A": r["option_a"],
                    "B": r["option_b"],
                    "C": r["option_c"],
                    "D": r["option_d"],
                },
            }
            for r in rows
        ]
    })


@app.route("/api/submit", methods=["POST"])
def submit_quiz():
    data = request.get_json(force=True)
    category = data.get("category", "Science")
    difficulty = data.get("difficulty", "easy").lower()
    answers = data.get("answers", {})

    conn = get_db_connection()
    rows = conn.execute("""
        SELECT id, correct_option
        FROM questions
        WHERE category = ? AND difficulty = ?
    """, (category, difficulty)).fetchall()

    total = len(rows)
    score = sum(
        1 for r in rows
        if answers.get(str(r["id"])) and answers.get(str(r["id"])).upper() == r["correct_option"]
    )
    percentage = (score / total * 100) if total > 0 else 0
    passed = 1 if percentage >= 70 else 0

    conn.execute("""
        INSERT INTO attempts (category, difficulty, score, total, passed)
        VALUES (?, ?, ?, ?, ?)
    """, (category, difficulty, score, total, passed))
    conn.commit()
    conn.close()

    return jsonify({
        "score": score,
        "total": total,
        "percentage": round(percentage, 1),
        "passed": bool(passed),
        "unlocks_hard": bool(passed and difficulty == "easy"),
    })


@app.route("/api/attempts")
def get_attempts():
    conn = get_db_connection()
    rows = conn.execute("""
        SELECT id, category, difficulty, score, total, passed, created_at
        FROM attempts
        ORDER BY id DESC
        LIMIT 10
    """).fetchall()
    conn.close()
    return jsonify({"attempts": [dict(r) for r in rows]})


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)