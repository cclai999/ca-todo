import os
from src.application.use_cases.create_todo import CreateTodoUseCase
from src.application.use_cases.get_todo import GetTodoUseCase
from src.application.use_cases.list_todos import ListTodosUseCase
from src.application.use_cases.update_todo import UpdateTodoUseCase
from src.application.use_cases.delete_todo import DeleteTodoUseCase

def create_app_use_cases():
    repo_type = os.getenv("REPO_TYPE", "in_memory")

    if repo_type == "postgres":
        # from src.adapter.persistence.sqlalchemy_repository import SqlAlchemyTodoRepository
        dsn = os.getenv("POSTGRES_DSN")
        # repository = SqlAlchemyTodoRepository(database_url=dsn)
    elif repo_type == "sqlite":
        # from src.adapter.persistence.sqlalchemy_repository import SqlAlchemyTodoRepository
        db_path = os.getenv("SQLITE_DB_PATH", "todos.db")
        # SQLite 連線字串轉換
        if db_path == ":memory:":
            database_url = "sqlite:///:memory:"
        else:
            database_url = f"sqlite:///{db_path}"
        # repository = SqlAlchemyTodoRepository(database_url=database_url)
    elif repo_type == "mongo":
        # from src.adapter.persistence.mongo_repository import MongoTodoRepository
        uri = os.getenv("MONGO_URI", "mongodb://todo_app_user:todo_app_password@localhost:27017/todo_db")
        database = os.getenv("MONGO_DATABASE", "todo_db")
        # repository = MongoTodoRepository(uri=uri, database=database)
    else:
        # 預設或備用，例如記憶體倉儲
        from src.adapter.persistence.in_memory_repository import InMemoryTodoRepository
        repository = InMemoryTodoRepository()

    use_cases = {
        "create": CreateTodoUseCase(todo_repository=repository),
        "get": GetTodoUseCase(todo_repository=repository),
        "list": ListTodosUseCase(todo_repository=repository),
        "update": UpdateTodoUseCase(todo_repository=repository),
        "delete": DeleteTodoUseCase(todo_repository=repository),
    }
    return use_cases