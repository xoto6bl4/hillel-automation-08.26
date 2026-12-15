import os

import allure
import pytest

from homework_25 import delete_result, get_result, init_db, query, save_result, update_result


@pytest.fixture(scope="session")
def table():
    init_db()


@pytest.fixture
def record_id(table):
    row = query("INSERT INTO results (number, result) VALUES (7, 49) RETURNING id", fetch=True)
    try:
        yield row[0]
    finally:
        query("DELETE FROM results WHERE id = %s", (row[0],))


@allure.feature("PostgreSQL")
def test_database_connection():
    with allure.step("Connect to PostgreSQL and read the current database name"):
        database = query("SELECT current_database()", fetch=True)
    with allure.step("Verify that the connection is to the configured database"):
        assert database == (os.environ["POSTGRES_DB"],)


@allure.feature("PostgreSQL")
def test_insert_result(table):
    with allure.step("Save the square of -7"):
        result_id = save_result(-7)
    try:
        with allure.step("Verify that PostgreSQL stored -7 and its square, 49"):
            row = query("SELECT number, result FROM results WHERE id = %s", (result_id,), fetch=True)
            assert row == (-7, 49)
    finally:
        with allure.step("Remove the inserted test record"):
            query("DELETE FROM results WHERE id = %s", (result_id,))


@allure.feature("PostgreSQL")
def test_select_result(record_id):
    with allure.step("Read the seeded record by ID"):
        record = get_result(record_id)
    with allure.step("Verify that the record contains the input 7 and the result 49"):
        assert record == (7, 49)


@allure.feature("PostgreSQL")
def test_update_result(record_id):
    with allure.step("Change the input to 8 and recalculate its square"):
        update_result(record_id, 8)
    with allure.step("Verify that PostgreSQL stored the updated pair 8 and 64"):
        row = query("SELECT number, result FROM results WHERE id = %s", (record_id,), fetch=True)
        assert row == (8, 64)


@allure.feature("PostgreSQL")
def test_delete_result(record_id):
    with allure.step("Delete the seeded record by ID"):
        delete_result(record_id)
    with allure.step("Verify that the deleted record is no longer in PostgreSQL"):
        assert query("SELECT id FROM results WHERE id = %s", (record_id,), fetch=True) is None
