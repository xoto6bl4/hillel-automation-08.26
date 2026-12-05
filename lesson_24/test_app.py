import os

import pytest

from homework_24 import delete_result, get_result, init_db, query, save_result, update_result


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


def test_database_connection():
    assert query("SELECT current_database()", fetch=True) == (os.environ["POSTGRES_DB"],)


def test_insert_result(table):
    result_id = save_result(-7)
    try:
        assert query("SELECT number, result FROM results WHERE id = %s", (result_id,), fetch=True) == (-7, 49)
    finally:
        query("DELETE FROM results WHERE id = %s", (result_id,))


def test_select_result(record_id):
    assert get_result(record_id) == (7, 49)


def test_update_result(record_id):
    update_result(record_id, 8)
    assert query("SELECT number, result FROM results WHERE id = %s", (record_id,), fetch=True) == (8, 64)


def test_delete_result(record_id):
    delete_result(record_id)
    assert query("SELECT id FROM results WHERE id = %s", (record_id,), fetch=True) is None
