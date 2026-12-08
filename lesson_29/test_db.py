
import pytest

import db


@pytest.fixture(scope="module")
def conn():
    connection = db.get_connection()
    db.init_db(connection)
    yield connection
    connection.close()


@pytest.fixture(autouse=True)
def clean_table(conn):
    with conn.cursor() as cur:
        cur.execute("TRUNCATE TABLE results RESTART IDENTITY")
    conn.commit()


def test_connection(conn):
    with conn.cursor() as cur:
        cur.execute("SELECT 1")
        assert cur.fetchone()[0] == 1


def test_insert(conn):
    new_id = db.insert_result(conn, "test", "42")
    assert isinstance(new_id, int)
    assert db.get_result(conn, new_id) == (new_id, "test", "42")


def test_update(conn):
    new_id = db.insert_result(conn, "test", "1")
    assert db.update_result(conn, new_id, "2") is True
    assert db.get_result(conn, new_id)[2] == "2"


def test_update_missing_record(conn):
    assert db.update_result(conn, 9999, "x") is False


def test_delete(conn):
    new_id = db.insert_result(conn, "test", "1")
    assert db.delete_result(conn, new_id) is True
    assert db.get_result(conn, new_id) is None


def test_delete_missing_record(conn):
    assert db.delete_result(conn, 9999) is False


def test_select_all(conn):
    db.insert_result(conn, "a", "1")
    db.insert_result(conn, "b", "2")
    rows = db.list_results(conn)
    assert [(r[1], r[2]) for r in rows] == [("a", "1"), ("b", "2")]


def test_select_empty(conn):
    assert db.list_results(conn) == []
