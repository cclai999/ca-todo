from src.application.ports.repository import TodoRepository

class DeleteTodoUseCase:
    def __init__(self, todo_repository: TodoRepository):
        self.todo_repository = todo_repository

    def execute(self, todo_id: str) -> bool:
        todo = self.todo_repository.get_by_id(todo_id)
        if not todo:
            return False
        
        self.todo_repository.delete(todo_id)
        return True