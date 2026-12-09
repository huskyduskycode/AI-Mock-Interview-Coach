import sqlite3

DATABASE_NAME = "interview.db"


def get_connection():
    """
    Create and return a connection to the SQLite database.
    """
    connection = sqlite3.connect(DATABASE_NAME)
    return connection

def create_tables():

    connection = get_connection()
    cursor = connection.cursor()

    # ==========================
    # Users Table
    # ==========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            resume_name TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # ==========================
    # Interviews Table
    # ==========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS interviews(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            interview_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            overall_score TEXT,
            overall_feedback TEXT,
            input_tokens INTEGER DEFAULT 0,
            output_tokens INTEGER DEFAULT 0,
            total_tokens INTEGER DEFAULT 0,

            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    # ==========================
    # Questions Table
    # ==========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS questions(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            interview_id INTEGER,
            question TEXT,
            answer TEXT,
            feedback TEXT,
            score TEXT,
            leetcode_problem_id TEXT,

            FOREIGN KEY(interview_id) REFERENCES interviews(id)
        )
    """)
    # ==========================
    # Users Table Migration
    # ==========================

    cursor.execute("PRAGMA table_info(users)")

    existing_user_columns = [
        column[1]
        for column in cursor.fetchall()
    ]

    if "supabase_user_id" not in existing_user_columns:
        cursor.execute("""
            ALTER TABLE users
            ADD COLUMN supabase_user_id TEXT
        """)

    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS
        idx_users_supabase_user_id
        ON users(supabase_user_id)
    """)

    # ==========================
    # Database Migration
    # ==========================

    cursor.execute("PRAGMA table_info(interviews)")
    existing_columns = [
        column[1]
        for column in cursor.fetchall()
    ]

    if "input_tokens" not in existing_columns:
        cursor.execute("""
            ALTER TABLE interviews
            ADD COLUMN input_tokens INTEGER DEFAULT 0
        """)

    if "output_tokens" not in existing_columns:
        cursor.execute("""
            ALTER TABLE interviews
            ADD COLUMN output_tokens INTEGER DEFAULT 0
        """)

    if "total_tokens" not in existing_columns:
        cursor.execute("""
            ALTER TABLE interviews
            ADD COLUMN total_tokens INTEGER DEFAULT 0
        """)

    # ==========================
    # Questions Table Migration
    # ==========================

    cursor.execute("PRAGMA table_info(questions)")
    existing_question_columns = [
        column[1]
        for column in cursor.fetchall()
    ]

    if "leetcode_problem_id" not in existing_question_columns:
        cursor.execute("""
            ALTER TABLE questions
            ADD COLUMN leetcode_problem_id TEXT
        """)

    connection.commit()
    connection.close()



def save_user(name, email, resume_name, supabase_user_id=None):
    """
    Save user details or reuse an existing user record.
    Returns the SQLite user ID.
    """

    connection = get_connection()
    cursor = connection.cursor()

    # Check whether this Supabase user already exists
    if supabase_user_id:

        cursor.execute("""
            SELECT id
            FROM users
            WHERE supabase_user_id = ?
        """, (supabase_user_id,))

        existing_user = cursor.fetchone()

        if existing_user:
            user_id = existing_user[0]

            cursor.execute("""
                UPDATE users
                SET name = ?, email = ?, resume_name = ?
                WHERE id = ?
            """, (name, email, resume_name, user_id))

            connection.commit()
            connection.close()

            return user_id

    # Create a new SQLite user
    cursor.execute("""
        INSERT INTO users(name, email, resume_name, supabase_user_id)
        VALUES (?, ?, ?, ?)
    """, (name, email, resume_name, supabase_user_id))

    connection.commit()

    user_id = cursor.lastrowid

    connection.close()

    return user_id



def save_interview(
    user_id,
    overall_score,
    overall_feedback,
    input_tokens=0,
    output_tokens=0,
    total_tokens=0
):
    """
    Save interview details into the database.
    Returns the generated interview ID.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO interviews(
            user_id,
            overall_score,
            overall_feedback,
            input_tokens,
            output_tokens,
            total_tokens
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        overall_score,
        overall_feedback,
        input_tokens,
        output_tokens,
        total_tokens
    ))

    connection.commit()

    interview_id = cursor.lastrowid

    connection.close()

    return interview_id


def update_interview(
    interview_id,
    overall_score,
    overall_feedback,
    input_tokens=None,
    output_tokens=None,
    total_tokens=None
):
    """
    Update overall interview information.
    """

    connection = get_connection()
    cursor = connection.cursor()

    # If token values are provided, update them.
    if (
        input_tokens is not None
        and output_tokens is not None
        and total_tokens is not None
    ):

        cursor.execute("""
            UPDATE interviews
            SET overall_score = ?,
                overall_feedback = ?,
                input_tokens = ?,
                output_tokens = ?,
                total_tokens = ?
            WHERE id = ?
        """, (
            overall_score,
            overall_feedback,
            input_tokens,
            output_tokens,
            total_tokens,
            interview_id
        ))

    else:

        cursor.execute("""
            UPDATE interviews
            SET overall_score = ?,
                overall_feedback = ?
            WHERE id = ?
        """, (
            overall_score,
            overall_feedback,
            interview_id
        ))

    connection.commit()
    connection.close()


def save_question(
    interview_id,
    question,
    answer,
    feedback,
    score,
    leetcode_problem_id=None
):
    """
    Save one interview question into the database.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO questions(
            interview_id,
            question,
            answer,
            feedback,
            score,
            leetcode_problem_id
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        interview_id,
        question,
        answer,
        feedback,
        score,
        leetcode_problem_id
    ))

    print("Inserted:", cursor.lastrowid)

    connection.commit()
    connection.close()

def get_asked_leetcode_ids(user_id):
    """
    Get LeetCode problem IDs already asked
    to a particular user.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT q.leetcode_problem_id
        FROM questions q
        JOIN interviews i
        ON q.interview_id = i.id
        WHERE i.user_id = ?
        AND q.leetcode_problem_id IS NOT NULL
    """, (user_id,))

    rows = cursor.fetchall()

    connection.close()

    return {
        str(row[0])
        for row in rows
    }    


def get_interview_history(user_id):
    """
    Get previous interviews for a user.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id,
            interview_date,
            overall_score,
            overall_feedback,
            input_tokens,
            output_tokens,
            total_tokens
        FROM interviews
        WHERE user_id = ?
        ORDER BY interview_date DESC
    """, (user_id,))

    history = cursor.fetchall()

    connection.close()

    return history


if __name__ == "__main__":

    create_tables()

    user_id = save_user(
        "Purnima",
        "purnima@gmail.com",
        "resume.pdf"
    )

    interview_id = save_interview(
        user_id,
        "9/10",
        "Excellent Communication",
        input_tokens=134,
        output_tokens=185,
        total_tokens=319
    )

    save_question(
        interview_id,
        "What is Python?",
        "Python is a programming language.",
        "Good Answer",
        "8/10"
    )

    save_question(
        interview_id,
        "Explain OOP.",
        "OOP is Object Oriented Programming.",
        "Excellent",
        "9/10"
    )

    print("Data Inserted Successfully!")
    print(f"User Saved Successfully! ID = {user_id}")
    print(f"Interview Saved Successfully! ID = {interview_id}")