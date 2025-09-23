from src.application.ports.repository import TodoRepository
from src.application.ports.dtos import TodoResponse

class GetTodoUseCase:
    def __init__(self, todo_repository: TodoRepository):
        self.todo_repository = todo_repository

    def execute(self, todo_id: str) -> TodoResponse | None:
        todo = self.todo_repository.get_by_id(todo_id)
        if todo:
            return TodoResponse.model_validate(todo)
        return None