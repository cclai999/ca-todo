
from pymongo import MongoClient
from typing import List, Optional, Dict, Any
from src.domain.todo import TodoItem
from src.application.ports.repository import TodoRepository


class MongoTodoRepository(TodoRepository):
    def __init__(self, uri: str, database: str):
        self.client = MongoClient(uri)
        self.db = self.client[database]
        self.collection = self.db.todos

    def _doc_to_entity(self, doc: Dict[str, Any]) -> TodoItem:
        """將 MongoDB 文檔轉換為 TodoItem 實體"""
        return TodoItem(
            id=doc["_id"],
            title=doc["title"],
            completed=doc["completed"]
        )

    def _entity_to_doc(self, todo: TodoItem) -> Dict[str, Any]:
        """將 TodoItem 實體轉換為 MongoDB 文檔"""
        return {
            "_id": todo.id,
            "title": todo.title,
            "completed": todo.completed
        }

    def add(self, todo: TodoItem) -> TodoItem:
        """新增待辦事項到 MongoDB"""
        doc = self._entity_to_doc(todo)
        self.collection.insert_one(doc)
        return todo

    def get_by_id(self, todo_id: str) -> Optional[TodoItem]:
        """根據 ID 查詢待辦事項"""
        doc = self.collection.find_one({"_id": todo_id})
        return self._doc_to_entity(doc) if doc else None

    def list_all(self) -> List[TodoItem]:
        """列出所有待辦事項"""
        return [self._doc_to_entity(doc) for doc in self.collection.find()]

    def update(self, todo: TodoItem) -> TodoItem:
        """更新待辦事項"""
        update_doc = {
            "$set": {
                "title": todo.title,
                "completed": todo.completed
            }
        }
        result = self.collection.update_one({"_id": todo.id}, update_doc)
        if result.matched_count == 0:
            raise ValueError(f"Todo with id {todo.id} not found")
        return todo

    def delete(self, todo_id: str) -> None:
        """刪除待辦事項"""
        result = self.collection.delete_one({"_id": todo_id})
        if result.deleted_count == 0:
            raise ValueError(f"Todo with id {todo_id} not found")

    def close(self) -> None:
        """關閉 MongoDB 連接"""
        if hasattr(self, 'client'):
            self.client.close()