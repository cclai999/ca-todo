from pydantic import BaseModel, Field
from typing import List

# --- Request DTOs ---
class CreateTodoRequest(BaseModel):
    title: str = Field(..., min_length=1, description="The title of the todo item.")

class UpdateTodoRequest(BaseModel):
    title: str | None = Field(None, min_length=1, description="The new title of the todo item.")
    completed: bool | None = None

# --- Response DTOs ---
class TodoResponse(BaseModel):
    id: str
    title: str
    completed: bool

    model_config = {"from_attributes": True}

class TodoListResponse(BaseModel):
    todos: List