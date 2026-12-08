
import os
import time

import psycopg2


def get_connection(retries: int = 10, delay: float = 2.0):
    params = {
        "host": os.getenv("POSTGRES_HOST", "localhost"),
        "port": int(os.getenv("POSTGRES_PORT", "5432")),
        "dbname": os.getenv("POSTGRES_DB", "appdb"),
        "user": os.getenv("POSTGRES_USER", "postgres"),
        "password": os.getenv("POSTGRES_PASSWORD", "postgres"),
    }
    last_error = None
    for attempt in range(1, retries + 1):
        try:
            return psycopg2.connect(**params)
        except psycopg2.OperationalError as e:
            last_error = e
            print(f"[db] попытка {attempt}/{retries} не удалась, жду {delay}с...")
            time.sleep(delay)
    raise last_error


def init_db(conn) -> None:
    with conn.cursor() as cur:
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS results (
                id         SERIAL PRIMARY KEY,
                name       TEXT NOT NULL,
                value      TEXT NOT NULL,
                created_at TIMESTAMP NOT NULL DEFAULT NOW()
            )
            """
        )
    conn.commit()


def insert_result(conn, name: str, value: str) -> int:
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO results (name, value) VALUES (%s, %s) RETURNING id",
            (name, value),
        )
        new_id = cur.fetchone()[0]
    conn.commit()
    return new_id


def get_result(conn, result_id: int):
    with conn.cursor() as cur:
        cur.execute(
            "SELECT id, name, value FROM results WHERE id = %s", (result_id,)
        )
        return cur.fetchone()


def list_results(conn):
    with conn.cursor() as cur:
        cur.execute("SELECT id, name, value FROM results ORDER BY id")
        return cur.fetchall()


def update_result(conn, result_id: int, value: str) -> bool:
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE results SET value = %s WHERE id = %s", (value, result_id)
        )
        updated = cur.rowcount > 0
    conn.commit()
    return updated


def delete_result(conn, result_id: int) -> bool:
    with conn.cursor() as cur:
        cur.execute("DELETE FROM results WHERE id = %s", (result_id,))
        deleted = cur.rowcount > 0
    conn.commit()
    return deleted
