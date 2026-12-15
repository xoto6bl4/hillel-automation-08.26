import argparse
import os
from contextlib import closing

import psycopg2


def connect_db():
    return psycopg2.connect(
        host=os.environ["POSTGRES_HOST"],
        port=os.environ.get("POSTGRES_PORT", "5432"),
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        connect_timeout=5,
    )


def query(sql, params=(), *, fetch=False):
    with closing(connect_db()) as conn, conn, conn.cursor() as cursor:
        cursor.execute(sql, params)
        if fetch:
            return cursor.fetchone()


def init_db():
    query("""
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            number NUMERIC NOT NULL,
            result NUMERIC NOT NULL
        )
    """)


def save_result(number):
    return query(
        "INSERT INTO results (number, result) VALUES (%s, %s) RETURNING id",
        (number, number ** 2),
        fetch=True,
    )[0]


def get_result(result_id):
    return query("SELECT number, result FROM results WHERE id = %s", (result_id,), fetch=True)


def update_result(result_id, number):
    query("UPDATE results SET number = %s, result = %s WHERE id = %s", (number, number ** 2, result_id))


def delete_result(result_id):
    query("DELETE FROM results WHERE id = %s", (result_id,))


def main():
    parser = argparse.ArgumentParser(description="Save the square of an integer to PostgreSQL.")
    parser.add_argument("number", type=int)
    number = parser.parse_args().number

    init_db()
    result_id = save_result(number)
    print(f"Saved {number} squared = {number ** 2} (id={result_id})")


if __name__ == "__main__":
    main()
