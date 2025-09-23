from src.domain.todo import TodoItem
from src.adapter.persistence.models import TodoORM

def domain_to_orm(todo_item: TodoItem) -> TodoORM:
    """轉換 Domain Model 到 ORM Model"""
    return TodoORM(
        id=todo_item.id,
        title=todo_item.title,
        completed=todo_item.completed
    )

def orm_to_domain(todo_orm: TodoORM) -> TodoItem:
    """轉換 ORM Model 到 Domain Model"""
    return TodoItem(
        id=todo_orm.id,
        title=todo_orm.title,
        completed=todo_orm.completed
    )