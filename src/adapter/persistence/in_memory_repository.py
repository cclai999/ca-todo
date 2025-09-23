from typing import List, Optional, Dict
from src.domain.todo import TodoItem
from src.application.ports.repository import TodoRepository

class InMemoryTodoRepository(TodoRepository):
    def __init__(self):
        self._todos: Dict = {}

    def add(self, todo: TodoItem) -> TodoItem:
        self._todos[todo.id] = todo
        return todo

    def get_by_id(self, todo_id: str) -> Optional[TodoItem]:
        return self._todos.get(todo_id)

    def list_all(self) -> List:
        return list(self._todos.values())

    def update(self, todo: TodoItem) -> TodoItem:
        if todo.id not in self._todos:
            raise ValueError(f"Todo with id {todo.id} not found")
        self._todos[todo.id] = todo
        return todo

    def delete(self, todo_id: str) -> None:
        if todo_id not in self._todos:
            raise ValueError(f"Todo with id {todo_id} not found")
        del self._todos[todo_id]