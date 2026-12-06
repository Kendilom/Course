
import math

import db


def main():
    conn = db.get_connection()
    db.init_db(conn)

    n = 10
    result = math.factorial(n)
    new_id = db.insert_result(conn, f"factorial({n})", str(result))
    print(f"Результат factorial({n}) = {result} збережений в БД (id={new_id})")

    print("Всі записи в таблиці results:")
    for row in db.list_results(conn):
        print("  ", row)

    conn.close()


if __name__ == "__main__":
    main()
