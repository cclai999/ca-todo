from src.application.ports.repository import TodoRepository
from src.application.ports.dtos import TodoListResponse, TodoResponse

class ListTodosUseCase:
    def __init__(self, todo_repository: TodoRepository):
        self.todo_repository = todo_repository

    def execute(self) -> TodoListResponse:
        todos = self.todo_repository.list_all()
        todo_responses = [TodoResponse(id=todo.id, title=todo.title, completed=todo.completed) for todo in todos]
        return TodoListResponse(todos=todo_responses)