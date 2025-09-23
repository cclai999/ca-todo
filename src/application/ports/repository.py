from abc import ABC, abstractmethod
from typing import List, Optional
from src.domain.todo import TodoItem

class TodoRepository(ABC):
    @abstractmethod
    def add(self, todo: TodoItem) -> TodoItem:
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, todo_id: str) -> Optional:
        raise NotImplementedError

    @abstractmethod
    def list_all(self) -> List:
        raise NotImplementedError

    @abstractmethod
    def update(self, todo: TodoItem) -> TodoItem:
        raise NotImplementedError

    @abstractmethod
    def delete(self, todo_id: str) -> None:
        raise NotImplementedError