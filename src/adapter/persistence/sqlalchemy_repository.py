from typing import List, Optional
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from src.domain.todo import TodoItem
from src.application.ports.repository import TodoRepository
from src.adapter.persistence.models import Base, TodoORM
from src.adapter.persistence.mappers import domain_to_orm, orm_to_domain

class SqlAlchemyTodoRepository(TodoRepository):
    def __init__(self, database_url: str):
        """
        初始化 SQLAlchemy repository

        Args:
            database_url: 資料庫連線字串，支援：
                - PostgreSQL: "postgresql://user:password@host:port/database"
                - SQLite 檔案: "sqlite:///path/to/database.db"
                - SQLite in-memory: "sqlite:///:memory:"
        """
        self.engine = create_engine(database_url, echo=False)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        self._create_tables()

    def _create_tables(self):
        """建立資料表結構"""
        Base.metadata.create_all(bind=self.engine)

    def _get_session(self) -> Session:
        """取得資料庫會話"""
        return self.SessionLocal()

    def add(self, todo: TodoItem) -> TodoItem:
        session = self._get_session()
        try:
            todo_orm = domain_to_orm(todo)
            session.add(todo_orm)
            session.commit()
            return todo
        finally:
            session.close()

    def get_by_id(self, todo_id: str) -> Optional[TodoItem]:
        session = self._get_session()
        try:
            todo_orm = session.query(TodoORM).filter(TodoORM.id == todo_id).first()
            if todo_orm:
                return orm_to_domain(todo_orm)
            return None
        finally:
            session.close()

    def list_all(self) -> List[TodoItem]:
        session = self._get_session()
        try:
            todo_orms = session.query(TodoORM).all()
            return [orm_to_domain(todo_orm) for todo_orm in todo_orms]
        finally:
            session.close()

    def update(self, todo: TodoItem) -> TodoItem:
        session = self._get_session()
        try:
            todo_orm = session.query(TodoORM).filter(TodoORM.id == todo.id).first()
            if not todo_orm:
                raise ValueError(f"Todo with id {todo.id} not found")
            todo_orm.title = todo.title
            todo_orm.completed = todo.completed
            session.commit()
            return todo
        finally:
            session.close()

    def delete(self, todo_id: str) -> None:
        session = self._get_session()
        try:
            todo_orm = session.query(TodoORM).filter(TodoORM.id == todo_id).first()
            if not todo_orm:
                raise ValueError(f"Todo with id {todo_id} not found")
            session.delete(todo_orm)
            session.commit()
        finally:
            session.close()