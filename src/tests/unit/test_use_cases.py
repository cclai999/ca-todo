import pytest
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from src.domain.todo import TodoItem
from src.application.use_cases.create_todo import CreateTodoUseCase
from src.application.use_cases.get_todo import GetTodoUseCase
from src.application.use_cases.list_todos import ListTodosUseCase
from src.application.use_cases.update_todo import UpdateTodoUseCase
from src.application.use_cases.delete_todo import DeleteTodoUseCase
from src.application.ports.dtos import CreateTodoRequest, UpdateTodoRequest
from src.adapter.persistence.in_memory_repository import InMemoryTodoRepository

@pytest.fixture
def in_memory_repo():
    return InMemoryTodoRepository()

def test_create_todo_use_case(in_memory_repo):
    create_use_case = CreateTodoUseCase(todo_repository=in_memory_repo)
    request = CreateTodoRequest(title="Test Todo")
    
    response = create_use_case.execute(request)
    
    assert response.title == "Test Todo"
    assert response.completed is False
    assert response.id is not None
    
    # Verify it was actually stored
    stored_todo = in_memory_repo.get_by_id(response.id)
    assert stored_todo is not None
    assert stored_todo.title == "Test Todo"

def test_get_todo_use_case(in_memory_repo):
    # Arrange
    existing_todo = TodoItem(title="Existing Todo")
    in_memory_repo.add(existing_todo)
    get_use_case = GetTodoUseCase(todo_repository=in_memory_repo)
    
    # Act
    response = get_use_case.execute(existing_todo.id)
    
    # Assert
    assert response is not None
    assert response.id == existing_todo.id
    assert response.title == "Existing Todo"

def test_get_nonexistent_todo(in_memory_repo):
    get_use_case = GetTodoUseCase(todo_repository=in_memory_repo)
    response = get_use_case.execute("nonexistent-id")
    assert response is None


def test_list_todos_use_case(in_memory_repo):
    """測試列出所有待辦事項 use case"""
    # Arrange - 添加多個 todos
    todo1 = TodoItem(title="Todo 1")
    todo2 = TodoItem(title="Todo 2")
    todo2.mark_as_completed()
    in_memory_repo.add(todo1)
    in_memory_repo.add(todo2)
    list_use_case = ListTodosUseCase(todo_repository=in_memory_repo)

    # Act
    response = list_use_case.execute()

    # Assert
    assert len(response.todos) == 2
    titles = [todo.title for todo in response.todos]
    assert "Todo 1" in titles
    assert "Todo 2" in titles

    # 驗證不同狀態的 todos
    completed_count = sum(1 for todo in response.todos if todo.completed)
    assert completed_count == 1


def test_list_todos_empty_repository(in_memory_repo):
    """測試列出空的 repository 中的待辦事項"""
    list_use_case = ListTodosUseCase(todo_repository=in_memory_repo)

    response = list_use_case.execute()

    assert len(response.todos) == 0


def test_update_todo_use_case(in_memory_repo):
    """測試更新待辦事項 use case"""
    # Arrange
    existing_todo = TodoItem(title="Original Title")
    in_memory_repo.add(existing_todo)
    update_use_case = UpdateTodoUseCase(todo_repository=in_memory_repo)

    # Act - 更新標題和狀態
    request = UpdateTodoRequest(title="Updated Title", completed=True)
    response = update_use_case.execute(existing_todo.id, request)

    # Assert
    assert response is not None
    assert response.title == "Updated Title"
    assert response.completed is True
    assert response.id == existing_todo.id

    # 驗證 repository 中的資料確實更新
    stored_todo = in_memory_repo.get_by_id(existing_todo.id)
    assert stored_todo.title == "Updated Title"
    assert stored_todo.completed is True


def test_update_todo_partial(in_memory_repo):
    """測試部分更新待辦事項 use case"""
    # Arrange
    existing_todo = TodoItem(title="Original Title")
    existing_todo.mark_as_completed()
    in_memory_repo.add(existing_todo)
    update_use_case = UpdateTodoUseCase(todo_repository=in_memory_repo)

    # Act - 只更新標題
    request = UpdateTodoRequest(title="Only Title Updated")
    response = update_use_case.execute(existing_todo.id, request)

    # Assert
    assert response is not None
    assert response.title == "Only Title Updated"
    assert response.completed is True  # 狀態應該保持不變

    # Act - 只更新狀態
    request = UpdateTodoRequest(completed=False)
    response = update_use_case.execute(existing_todo.id, request)

    # Assert
    assert response is not None
    assert response.title == "Only Title Updated"  # 標題應該保持不變
    assert response.completed is False


def test_update_nonexistent_todo(in_memory_repo):
    """測試更新不存在的待辦事項"""
    update_use_case = UpdateTodoUseCase(todo_repository=in_memory_repo)
    request = UpdateTodoRequest(title="New Title")

    response = update_use_case.execute("nonexistent-id", request)

    assert response is None


def test_delete_todo_use_case(in_memory_repo):
    """測試刪除待辦事項 use case"""
    # Arrange
    existing_todo = TodoItem(title="To be deleted")
    in_memory_repo.add(existing_todo)
    delete_use_case = DeleteTodoUseCase(todo_repository=in_memory_repo)

    # Act
    result = delete_use_case.execute(existing_todo.id)

    # Assert
    assert result is True

    # 驗證 repository 中的資料確實被刪除
    stored_todo = in_memory_repo.get_by_id(existing_todo.id)
    assert stored_todo is None


def test_delete_nonexistent_todo(in_memory_repo):
    """測試刪除不存在的待辦事項"""
    delete_use_case = DeleteTodoUseCase(todo_repository=in_memory_repo)

    result = delete_use_case.execute("nonexistent-id")

    assert result is False


def test_domain_model_business_logic_integration(in_memory_repo):
    """測試 Domain Model 業務邏輯與 Use Cases 的整合"""
    # 這是業務邏輯測試，適合放在 use case 層級
    create_use_case = CreateTodoUseCase(todo_repository=in_memory_repo)
    update_use_case = UpdateTodoUseCase(todo_repository=in_memory_repo)

    # 創建待辦事項
    create_request = CreateTodoRequest(title="業務邏輯測試")
    created_todo = create_use_case.execute(create_request)

    # 使用 Domain Model 的業務邏輯進行更新
    update_request = UpdateTodoRequest(completed=True)
    updated_todo = update_use_case.execute(created_todo.id, update_request)

    # 驗證業務邏輯正確執行
    assert updated_todo.completed is True
    assert updated_todo.title == "業務邏輯測試"

    # 再次切換狀態
    update_request = UpdateTodoRequest(completed=False)
    updated_todo = update_use_case.execute(created_todo.id, update_request)

    assert updated_todo.completed is False