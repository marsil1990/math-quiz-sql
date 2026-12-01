import sqlite3
from contextlib import closing
from pathlib import Path
import json
DATABASE_PATH = Path(__file__).with_name("math_quiz.db")


def connect():
    # Open the database file. SQLLite creates the file if it doesn't exist.
    connection = sqlite3.connect(DATABASE_PATH)
    
    #Enable foreign key checks for this connection.
    #This prevents a question from referring to a topic that doesn't exist.
    connection.execute("PRAGMA foreign_keys=ON")
    return connection

def initialize_database():
    #Open a connection and close it automatically when this block finishes.
    with closing(connect()) as connection:
        #executescript() runs multiple SQL statements.
        #IF NOT EXISTS lets us run this file again with the same database.
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS topics(
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL UNIQUE
                );
                
                CREATE TABLE IF NOT EXISTS questions(
                    id INTEGER PRIMARY KEY,
                    question TEXT NOT NULL,
                    answer REAL NOT NULL,
                    topic_id INTEGER NOT NULL REFERENCES topics(id)
                    );
                    """)
        # sqlite_master contains information about the database's tables
        # and other objects. This query gets the table names in alphabetical order.
        # fetchall() returns the rows as a list of tuples, one tuple per table.
        tables = connection.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            ORDER BY name
                                    """).fetchall()
        print("Tables:",", ".join(name for (name,)in tables))
        
def seed_questions(path):
    with closing(connect()) as connection, connection:
        connection.execute("BEGIN IMMEDIATE")
        
        # Version 1 means the original JSON questions were already imported.
        if connection.execute("PRAGMA user_version").fetchone()[0] == 1:
            return
        
        if path.exists():
            with path.open(encoding="utf-8") as file:
                questions = json.load(file)
                
                for item in questions:
                    topic = item["topic"]
                    connection.execute("""
                        INSERT INTO topics (name)
                        VALUES (?)
                        ON CONFLICT(name) DO NOTHING
                        """, (topic,))
                    
                    topic_id = connection.execute("""
                        SELECT id FROM topics WHERE name = ?
                        """, (topic,)).fetchone()[0]
                    
                    # Skip a question with the same text in the same topic
                    connection.execute("""
                    INSERT INTO questions (question, answer, topic_id)
                    SELECT ?, ?, ?
                    WHERE NOT EXISTS (
                        SELECT 1
                        FROM questions
                        WHERE question = ? AND topic_id = ?
                    )
                    """, (
                        item["question"],
                        item["answer"],
                        topic_id,
                        item["question"],
                        topic_id,
                    ))
                connection.execute("PRAGMA user_version = 1")
def list_topics():
    with closing(connect()) as connection:
        rows =  connection.execute("SELECT name FROM topics ORDER BY name")
        return [name for (name,) in rows]
    
def list_questions(topic):
    sql = """
    SELECT questions.id, questions.question, topics.Name AS topic, questions.answer
    FROM questions
    INNER JOIN topics ON questions.topic_id = topics.id
    """
    parameters = ()
    if topic is not None:
        sql += "WHERE topics.name = ?"
        parameters = (topic,)
    with closing(connect()) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(sql + " ORDER BY questions.id", parameters)
        return [dict(row) for row in rows]
def find_answer(question_id):

    with closing(connect()) as connection:
        row = connection.execute("SELECT answer FROM questions WHERE id = ?", (question_id,)).fetchone()
        if row is None:
            return None

        return row[0]
    
def add_topic(name):
     with closing(connect()) as connection:
            cursor = connection.execute("INSERT INTO topics (name) VALUES (?) ON CONFLICT(name) DO NOTHING", (name,))
            connection.commit()
            return cursor.rowcount == 1
        
def add_question(topic, question, answer):
    with closing(connect()) as connection:
        topic_id = connection.execute("SELECT id FROM topics WHERE name = ?", (topic,)).fetchone()
        if  topic_id is None:
            return
        cursor = connection.execute("INSERT INTO questions (question, answer, topic_id) VALUES (?, ?, ?)", (question, answer, topic_id[0]))
        connection.commit()
        return cursor.lastrowid
    
def deleteQuestion(questionId):
    with closing(connect()) as connection:
            cursor = connection.execute("DELETE FROM questions WHERE id = ?", (questionId,))
            connection.commit()
            return cursor.rowcount == 1
        
def editQuestion(question_id,question, answer, topic):
    with closing(connect()) as connection:
        topic_id = connection.execute("SELECT id FROM topics WHERE topics.name = ?",(topic,),).fetchone()
        if  topic_id is None:
            return False
        cursor = connection.execute("UPDATE questions SET question = ?, answer = ?, topic_id = ? WHERE id = ?", (question, answer, topic_id[0], question_id,))
        connection.commit()
        return cursor.rowcount == 1

        
        
if __name__ == "__main__":
    initialize_database()