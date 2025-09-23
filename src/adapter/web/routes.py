
from apiflask import APIFlask, abort
from pydantic import ValidationError
from src.application.ports.dtos import CreateTodoRequest, UpdateTodoRequest
from src.adapter.web.schemas import (
    CreateTodoSchema,
    UpdateTodoSchema,
    TodoResponseSchema,
    TodoListResponseSchema
)


# 假設 use_cases 已透過工廠模式被注入
# from some_factory import create_todo_use_case, get_todo_use_case
def register_routes(app: APIFlask, use_cases: dict):

    @app.errorhandler(ValueError)
    def handle_value_error(error):
        """處理 ValueError 異常，轉換為 404 錯誤"""
        return {"message": str(error)}, 404

    @app.post('/todos')
    @app.input(CreateTodoSchema)
    @app.output(TodoResponseSchema, status_code=201)
    def create_todo_endpoint(json_data):
        """Create a new todo item."""
        request_dto = CreateTodoRequest(**json_data)
        result_dto = use_cases["create"].execute(request_dto)
        return result_dto

    @app.get('/todos/<string:todo_id>')
    @app.output(TodoResponseSchema)
    def get_todo_endpoint(todo_id: str):
        """Get a single todo item by its ID."""
        result_dto = use_cases["get"].execute(todo_id)
        if result_dto:
            return result_dto
        abort(404, f"Todo with id {todo_id} not found")

    @app.get('/todos')
    @app.output(TodoListResponseSchema)
    def list_todos_endpoint():
        """Get a list of all todo items."""
        return use_cases["list"].execute()

    @app.patch('/todos/<string:todo_id>')
    @app.input(UpdateTodoSchema)
    @app.output(TodoResponseSchema)
    def update_todo_endpoint(todo_id: str, json_data):
        """Update a todo item."""
        request_dto = UpdateTodoRequest(**json_data)
        result_dto = use_cases["update"].execute(todo_id, request_dto)
        if result_dto:
            return result_dto
        abort(404, f"Todo with id {todo_id} not found")

    @app.delete('/todos/<string:todo_id>')
    @app.output({}, status_code=204)
    def delete_todo_endpoint(todo_id: str):
        """Delete a todo item."""
        success = use_cases["delete"].execute(todo_id)
        if not success:
            abort(404, f"Todo with id {todo_id} not found")
        return ''