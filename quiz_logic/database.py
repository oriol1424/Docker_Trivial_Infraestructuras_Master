import os
import psycopg2
from typing import Dict, List, Any, Optional

def get_db_connection_params() -> Dict[str, str]:
    db_host: str = os.environ.get("DB_HOST", "db")
    return {
        "host": db_host,
        "port": "5432",
        "database": os.environ.get("POSTGRES_DB", "quiz_ranking_db"),
        "user": os.environ.get("POSTGRES_USER", "quizuser"),
        "password": os.environ.get("POSTGRES_PASSWORD", "infrastructuracontra"),
        "client_encoding": "utf8"
    }


def setup_db() -> Optional[psycopg2.extensions.connection]:
    params: Dict[str, str] = get_db_connection_params()
    try:
        conn: psycopg2.extensions.connection = psycopg2.connect(**params)
        cursor: psycopg2.extensions.cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS quiz_scores (
                id SERIAL PRIMARY KEY,
                username VARCHAR(100) NOT NULL,
                score INTEGER NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        conn.commit()
        cursor.close()
        return conn
    except Exception as e:
        return None


def save_score(conn: psycopg2.extensions.connection, username: str, score: int) -> None:
    if conn:
        try:
            cursor: psycopg2.extensions.cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO quiz_scores (username, score) VALUES (%s, %s)",
                (username, score)
            )
            conn.commit()
            cursor.close()
        except Exception as e:
            pass


def get_ranking(conn: psycopg2.extensions.connection) -> List[Dict[str, Any]]:
    if not conn:
        return []
    try:
        cursor: psycopg2.extensions.cursor = conn.cursor()

        # Consulta simplificada: solo trae User y Best Score
        cursor.execute("""
            SELECT 
                username, 
                MAX(score) AS best_score
            FROM quiz_scores
            GROUP BY username
            ORDER BY best_score DESC
            LIMIT 10;
        """)
        ranking_data: List[tuple] = cursor.fetchall()
        cursor.close()

        return [{
            "User": row[0],
            "Best Score": row[1]
        } for row in ranking_data]

    except Exception as e:
        return []