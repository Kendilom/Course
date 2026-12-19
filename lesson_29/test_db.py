import allure
import pytest

import db


@allure.step("Підключитись до БД и створити таблицю")
def open_connection():
    connection = db.get_connection()
    db.init_db(connection)
    return connection


@pytest.fixture(scope="module")
def conn():
    connection = open_connection()
    yield connection
    with allure.step("Закрити з'єднання з БД"):
        connection.close()


@pytest.fixture(autouse=True)
def clean_table(conn):
    with allure.step("Очистити таблицю results"):
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE results RESTART IDENTITY")
        conn.commit()


@allure.epic("Робота з БД")
@allure.feature("Перевірка")
class TestConnection:

    @allure.title("З'єднання з БД встановлено")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_connection(self, conn):
        with allure.step("Виконати SELECT 1"):
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                result = cur.fetchone()[0]
        with allure.step("Перевірити, що результат це 1"):
            assert result == 1


@allure.epic("Робота з БД")
@allure.feature("CRUD")
class TestCrud:

    @allure.title("Вставка запису повертає id")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_insert(self, conn):
        with allure.step("Вставити запис ('test', '42')"):
            new_id = db.insert_result(conn, "test", "42")
        with allure.step("Перевірити, що id це int"):
            assert isinstance(new_id, int)
        with allure.step("Прочитати запис та порівняти"):
            assert db.get_result(conn, new_id) == (new_id, "test", "42")

    @allure.title("Оновлення існуючого запису")
    def test_update(self, conn):
        with allure.step("Вставити запис із значенням '1'"):
            new_id = db.insert_result(conn, "test", "1")
        with allure.step("Оновити значення на '2'"):
            assert db.update_result(conn, new_id, "2") is True
        with allure.step("Перевірити нове значення"):
            assert db.get_result(conn, new_id)[2] == "2"

    @allure.title("Оновлення неіснуючого запису повертає False")
    def test_update_missing_record(self, conn):
        with allure.step("Оновити запис з id=9999"):
            assert db.update_result(conn, 9999, "x") is False

    @allure.title("Видалення неіснуючого запису")
    def test_delete(self, conn):
        with allure.step("Вставити запис"):
            new_id = db.insert_result(conn, "test", "1")
        with allure.step("Видалити запис"):
            assert db.delete_result(conn, new_id) is True
        with allure.step("Перевірити, що запису більше нема"):
            assert db.get_result(conn, new_id) is None

    @allure.title("Видалення відсутнього запису повертає False")
    def test_delete_missing_record(self, conn):
        with allure.step("Видалити запис з id=9999"):
            assert db.delete_result(conn, 9999) is False

    @allure.title("Вибірка усіх записей")
    def test_select_all(self, conn):
        with allure.step("Вставити два записи"):
            db.insert_result(conn, "a", "1")
            db.insert_result(conn, "b", "2")
        with allure.step("Отримати список та порівняти"):
            rows = db.list_results(conn)
            allure.attach(str(rows), name="rows", attachment_type=allure.attachment_type.TEXT)
            assert [(r[1], r[2]) for r in rows] == [("a", "1"), ("b", "2")]

    @allure.title("Вибірка з порожньої таблицы")
    def test_select_empty(self, conn):
        with allure.step("Отримати список з порожньої таблиці"):
            assert db.list_results(conn) == []