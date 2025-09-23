import pytest
from src.domain.todo import TodoItem
from src.adapter.persistence.sqlalchemy_repository import SqlAlchemyTodoRepository

@pytest.fixture
def repository():
    """建立使用 in-memory SQLite 的 repository"""
    return SqlAlchemyTodoRepository(database_url="sqlite:///:memory:")

def test_add_todo(repository):
    """測試新增待辦事項"""
    todo = TodoItem(title="測試待辦事項")

    result = repository.add(todo)

    assert result.id == todo.id
    assert result.title == "測試待辦事項"
    assert result.completed is False

def test_get_todo_by_id(repository):
    """測試透過 ID 取得待辦事項"""
    todo = TodoItem(title="測試待辦事項")
    repository.add(todo)

    result = repository.get_by_id(todo.id)

    assert result is not None
    assert result.id == todo.id
    assert result.title == "測試待辦事項"

def test_get_nonexistent_todo(repository):
    """測試取得不存在的待辦事項"""
    result = repository.get_by_id("nonexistent-id")

    assert result is None

def test_list_all_todos(repository):
    """測試列出所有待辦事項"""
    todo1 = TodoItem(title="待辦事項1")
    todo2 = TodoItem(title="待辦事項2")
    repository.add(todo1)
    repository.add(todo2)

    result = repository.list_all()

    assert len(result) == 2
    titles = [todo.title for todo in result]
    assert "待辦事項1" in titles
    assert "待辦事項2" in titles

def test_update_todo(repository):
    """測試更新待辦事項"""
    todo = TodoItem(title="原始標題")
    repository.add(todo)

    todo.update_title("更新後標題")
    todo.mark_as_completed()

    result = repository.update(todo)

    assert result.title == "更新後標題"
    assert result.completed is True

    # 驗證資料庫中的資料確實更新
    fetched = repository.get_by_id(todo.id)
    assert fetched.title == "更新後標題"
    assert fetched.completed is True

def test_delete_todo(repository):
    """測試刪除待辦事項"""
    todo = TodoItem(title="要被刪除的待辦事項")
    repository.add(todo)

    repository.delete(todo.id)

    result = repository.get_by_id(todo.id)
    assert result is None

def test_update_nonexistent_todo(repository):
    """測試更新不存在的待辦事項"""
    nonexistent_todo = TodoItem(
        id="nonexistent-id",
        title="不存在的待辦事項",
        completed=False
    )
    with pytest.raises(ValueError, match="Todo with id nonexistent-id not found"):
        repository.update(nonexistent_todo)

def test_delete_nonexistent_todo(repository):
    """測試刪除不存在的待辦事項"""
    with pytest.raises(ValueError, match="Todo with id nonexistent-id not found"):
        repository.delete("nonexistent-id")

def test_empty_repository(repository):
    """測試空的 repository"""
    result = repository.list_all()
    assert len(result) == 0

