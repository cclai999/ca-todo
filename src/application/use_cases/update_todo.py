from src.application.ports.repository import TodoRepository
from src.application.ports.dtos import UpdateTodoRequest, TodoResponse

class UpdateTodoUseCase:
    def __init__(self, todo_repository: TodoRepository):
        self.todo_repository = todo_repository

    def execute(self, todo_id: str, request: UpdateTodoRequest) -> TodoResponse | None:
        todo_to_update = self.todo_repository.get_by_id(todo_id)
        if not todo_to_update:
            return None

        if request.title is not None:
            todo_to_update.update_title(request.title)
        
        if request.completed is not None:
            if request.completed:
                todo_to_update.mark_as_completed()
            else:
                todo_to_update.mark_as_incomplete()

        updated_todo = self.todo_repository.update(todo_to_update)
        return TodoResponse.model_validate(updated_todo)