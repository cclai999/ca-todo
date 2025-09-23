## git history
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
  - 提供 PostgreSQL Docker Compose 設定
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