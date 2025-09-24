## Git History
- step1. 加入 domain model & use cases test
- step2. 加入 use cases 實作, input & output port, and in-memory repository 實作. pass all use cases test.
- step3. 實作 Web 適配器層和 REST API
  - 建立 APIFlask REST 端點 (web/routes.py)
  - 實作 Marshmallow 驗證 schemas (web/schemas.py)
  - 建立依賴注入工廠 (composition/factory.py)
  - 新增整合測試 (integration/test_api.py)
  - 提供環境設定範例 (.env-example)
  - 完整的 HTTP API: POST, GET, PATCH, DELETE /todos
  - 更新主程式以啟動 Web 伺服器
- step4. 實作 SQLAlchemy persistence adapter
  - 建立 ORM 模型定義 (models.py)
  - 實作 Domain ↔ ORM 轉換器 (mappers.py)
  - 實作 SQLAlchemy Repository (sqlalchemy_repository.py)
  - 支援 PostgreSQL 和 SQLite 資料庫
  - 新增 SQLAlchemy Repository 單元測試
  - 提供 PostgreSQL Docker Compose 部署設定
  - 遵循 Clean Architecture 持久化層設計
- step5. 實作 MongoDB persistence adapter
  - 建立 MongoDB Repository 實作 (mongo_repository.py)
  - 實作 Domain Model ↔ MongoDB 文檔轉換器
  - 支援 PyMongo 驅動程式整合
  - 新增 MongoDB Repository 單元測試
  - 提供 MongoDB Docker Compose 部署設定
  - 建立 MongoDB 初始化腳本和範例資料
  - 更新依賴注入工廠支援 MongoDB
  - 遵循 Clean Architecture 持久化層設計

## 架構

這是一個採用乾淨架構的待辦事項應用程式，具有清楚的關注點分離：

### 層級結構
- **領域層** (`src/domain/`): 核心業務實體和邏輯
  - `TodoItem`: 主要實體，包含業務規則 (mark_as_completed, mark_as_incomplete, update_title)

- **應用層** (`src/application/`): 使用案例和介面
  - `ports/repository.py`: 抽象儲存庫介面
  - `ports/dtos.py`: 請求/回應 DTO，使用 Pydantic 驗證
  - `use_cases/`: 個別使用案例實作 (建立、取得、列表、更新、刪除)

- **適配器層** (`src/adapter/`): 外部關注點和實作
  - `persistence/`: 儲存庫實作，採用 Domain Model 與 ORM Model 分離設計
    - `models.py`: SQLAlchemy ORM 模型定義
    - `mappers.py`: Domain Model ↔ ORM Model 轉換器
    - `in_memory_repository.py`: 記憶體實作
    - `sqlalchemy_repository.py`: 統一的 SQLAlchemy 實作 (支援 PostgreSQL 和 SQLite)
    - `mongo_repository.py`: MongoDB + PyMongo 實作
  - `web/routes.py`: APIFlask REST 端點
  - `web/schemas.py`: Marshmallow 驗證 schemas
  - `composition/factory.py`: 依賴注入工廠

### 依賴注入模式
應用程式在 `src/adapter/composition/factory.py` 使用工廠模式，根據環境設定配置依賴項。工廠會使用適當的儲存庫實作建立使用案例。

### API 結構
在 `src/adapter/web/routes.py` 的 RESTful 端點：
- `POST /todos` - 建立待辦事項
- `GET /todos/<id>` - 取得特定待辦事項
- `GET /todos` - 列出所有待辦事項
- `PATCH /todos/<id>` - 更新待辦事項
- `DELETE /todos/<id>` - 刪除待辦事項

### 測試
專案包含兩種測試層級：

#### 單元測試 (`src/tests/unit/`)
- **使用案例測試**: 使用 pytest 和 fixtures 進行儲存庫模擬，專注於業務邏輯和 Domain Model 驗證
  - **CreateTodoUseCase**: 測試待辦事項創建和業務邏輯驗證
  - **GetTodoUseCase**: 測試獲取待辦事項，包含不存在項目的處理
  - **ListTodosUseCase**: 測試列出所有待辦事項，包含空 repository 情況
  - **UpdateTodoUseCase**: 測試完整更新、部分更新、不存在項目更新
  - **DeleteTodoUseCase**: 測試刪除待辦事項，包含不存在項目的處理

- **業務邏輯驗證**:
  - Domain Model 與 Use Case 的完整整合測試
  - 部分更新邏輯驗證 (只更新標題或狀態)
  - 狀態轉換測試 (completed ↔ incomplete)
  - 邊界情況處理 (空數據、不存在項目)

## 指令

### 開發
- **啟動 Flask 開發伺服器**: `python main.py` (預設在 port 5500)
- **執行所有測試**: `pytest src/tests/`
- **執行單元測試**: `pytest src/tests/unit/ -v`
- **執行 API 整合測試**: `pytest src/tests/integration/ -v`
- **執行特定測試**: `pytest src/tests/unit/test_use_cases.py::test_create_todo_use_case`
- **執行 In-Memory Repository 測試**: `pytest src/tests/unit/test_in_memory_repository.py -v`
- **執行 SQLAlchemy Repository 測試**: `pytest src/tests/unit/test_sqlalchemy_repository.py -v`
- **安裝依賴套件**: (專案使用 uv 進行依賴管理)
```bash
uv pip install .
uv pip compile
uv tree 
```

### Docker 開發環境
#### PostgreSQL
- cd deployment
- **啟動 PostgreSQL 容器**: `docker-compose -f docker-compose-postgres.yml up -d`
- **停止 PostgreSQL 容器**: `docker-compose -f docker-compose-postgres.yml down`
- **查看容器狀態**: `docker-compose -f docker-compose-postgres.yml ps`
- **連線到 PostgreSQL**: `docker exec -it todo-postgres psql -U todo_user -d todo_db`
- **清除容器和資料**: `docker-compose -f docker-compose-postgres.yml down -v`

#### MongoDB
- cd deployment
- **啟動 MongoDB 容器**: `docker-compose -f docker-compose-mongo.yml up -d`
- **停止 MongoDB 容器**: `docker-compose -f docker-compose-mongo.yml down`
- **查看容器狀態**: `docker-compose -f docker-compose-mongo.yml ps`
- **連線到 MongoDB**: `docker exec -it todo-mongo mongosh -u todo_app_user -p todo_app_password --authenticationDatabase todo_db todo_db`
- **清除容器和資料**: `docker-compose -f docker-compose-mongo.yml down -v`

### 環境設定
根據您的儲存偏好建立 `.env` 檔案，包含以下變數：
- `REPO_TYPE`: "postgres", "sqlite", "mongo", "in_memory" 或留空使用記憶體儲存
- `POSTGRES_DSN`: PostgreSQL 連線字串 (使用 postgres 時)
- `SQLITE_DB_PATH`: SQLite 資料庫檔案路徑 (使用 sqlite 時，預設: "todos.db")
- `MONGO_URI`: MongoDB 連線字串 (使用 mongo 時)
- `MONGO_DATABASE`: MongoDB 資料庫名稱 (使用 mongo 時)

**建議開發設定**:
- **Docker + PostgreSQL**: `REPO_TYPE=postgres` + Docker 容器 (完整生產環境，需先啟動 PostgreSQL 容器)
- **Docker + MongoDB**: `REPO_TYPE=mongo` + Docker 容器 (NoSQL 環境，需先啟動 MongoDB 容器)
- **輕量開發**: `REPO_TYPE=sqlite` (持久化資料但無需外部資料庫)
- **快速測試**: `REPO_TYPE=sqlite` + `SQLITE_DB_PATH=:memory:` (SQLite in-memory，比純記憶體實作更真實)
- **單元測試**: `REPO_TYPE=in_memory` (最快速度，適合模擬測試)

**Docker PostgreSQL 設定**:
專案包含 `docker-compose-postgres.yml` 檔案，預設憑證：
- 資料庫: `todo_db`
- 使用者: `todo_user`
- 密碼: `todo_password`
- 連接埠: `5432`

**Docker MongoDB 設定**:
專案包含 `docker-compose-mongo.yml` 檔案，預設憑證：
- 資料庫: `todo_db`
- 管理員使用者: `todo_user` / `todo_password`
- 應用程式使用者: `todo_app_user` / `todo_app_password`
- 連接埠: `27017`