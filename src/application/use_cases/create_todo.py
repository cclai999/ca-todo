from src.domain.todo import TodoItem
from src.application.ports.repository import TodoRepository
from src.application.ports.dtos import CreateTodoRequest, TodoResponse

class CreateTodoUseCase:
    def __init__(self, todo_repository: TodoRepository):
        self.todo_repository = todo_repository

    def execute(self, request: CreateTodoRequest) -> TodoResponse:
        new_todo = TodoItem(title=request.title)
        created_todo = self.todo_repository.add(new_todo)
        return TodoResponse.model_validate(created_todo)