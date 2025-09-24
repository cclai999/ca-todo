"""
MongoDB Repository 單元測試
測試 MongoDB 整合功能
"""

import pytest
from src.domain.todo import TodoItem
from src.adapter.persistence.mongo_repository import MongoTodoRepository


@pytest.fixture
def mongo_repository():
    """建立 MongoDB repository fixture"""
    uri = "mongodb://todo_app_user:todo_app_password@localhost:27017/todo_db"
    database = "todo_db"

    repo = MongoTodoRepository(uri=uri, database=database)

    # 清理測試前的資料
    repo.collection.delete_many({})

    yield repo

    # 清理測試後的資料
    repo.collection.delete_many({})
    repo.close()


@pytest.fixture
def sample_todo():
    """建立測試用的 TodoItem"""
    return TodoItem(
        id="test-mongo-001",
        title="MongoDB 測試待辦事項",
        completed=False
    )


def test_add_todo(mongo_repository, sample_todo):
    """測試新增待辦事項"""
    added_todo = mongo_repository.add(sample_todo)

    assert added_todo.id == sample_todo.id
    assert added_todo.title == sample_todo.title
    assert added_todo.completed == sample_todo.completed


def test_get_by_id(mongo_repository, sample_todo):
    """測試根據 ID 查詢待辦事項"""
    mongo_repository.add(sample_todo)

    found_todo = mongo_repository.get_by_id("test-mongo-001")

    assert found_todo is not None
    assert found_todo.id == sample_todo.id
    assert found_todo.title == sample_todo.title
    assert found_todo.completed == sample_todo.completed


def test_get_by_id_not_found(mongo_repository):
    """測試查詢不存在的待辦事項"""
    found_todo = mongo_repository.get_by_id("non-existent-id")

    assert found_todo is None


def test_list_all(mongo_repository, sample_todo):
    """測試列出所有待辦事項"""
    mongo_repository.add(sample_todo)

    todo2 = TodoItem(
        id="test-mongo-002",
        title="第二個測試待辦事項",
        completed=True
    )
    mongo_repository.add(todo2)

    all_todos = mongo_repository.list_all()

    assert len(all_todos) >= 2

    # 檢查我們的測試資料是否在結果中
    test_ids = {todo.id for todo in all_todos}
    assert "test-mongo-001" in test_ids
    assert "test-mongo-002" in test_ids


def test_update_todo(mongo_repository, sample_todo):
    """測試更新待辦事項"""
    mongo_repository.add(sample_todo)

    # 更新待辦事項
    sample_todo.title = "MongoDB 測試待辦事項 (已更新)"
    sample_todo.mark_as_completed()

    updated_todo = mongo_repository.update(sample_todo)

    assert updated_todo.title == "MongoDB 測試待辦事項 (已更新)"
    assert updated_todo.completed is True

    # 從資料庫重新查詢確認更新成功
    found_todo = mongo_repository.get_by_id("test-mongo-001")
    assert found_todo.title == "MongoDB 測試待辦事項 (已更新)"
    assert found_todo.completed is True


def test_update_nonexistent_todo(mongo_repository):
    """測試更新不存在的待辦事項"""
    nonexistent_todo = TodoItem(
        id="non-existent-id",
        title="不存在的待辦事項",
        completed=False
    )

    with pytest.raises(ValueError, match="Todo with id non-existent-id not found"):
        mongo_repository.update(nonexistent_todo)


def test_delete_todo(mongo_repository, sample_todo):
    """測試刪除待辦事項"""
    mongo_repository.add(sample_todo)

    # 確認待辦事項存在
    found_todo = mongo_repository.get_by_id("test-mongo-001")
    assert found_todo is not None

    # 刪除待辦事項
    mongo_repository.delete("test-mongo-001")

    # 確認待辦事項已被刪除
    deleted_check = mongo_repository.get_by_id("test-mongo-001")
    assert deleted_check is None


def test_delete_nonexistent_todo(mongo_repository):
    """測試刪除不存在的待辦事項"""
    with pytest.raises(ValueError, match="Todo with id non-existent-id not found"):
        mongo_repository.delete("non-existent-id")


def test_empty_repository(mongo_repository):
    """測試空的 repository"""
    result = mongo_repository.list_all()
    assert len(result) == 0