import pytest
import json
import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from main import create_app


@pytest.fixture
def app():
    """Create and configure a test instance of the app."""
    # Set environment for testing
    os.environ['REPO_TYPE'] = 'in_memory'
    app = create_app()
    app.config['TESTING'] = True
    return app


@pytest.fixture
def client(app):
    """Create a test client for the app."""
    return app.test_client()


def test_create_todo(client):
    """測試建立待辦事項端點"""
    response = client.post('/todos',
                          data=json.dumps({'title': '測試待辦事項1'}),
                          content_type='application/json')

    assert response.status_code == 201
    data = response.get_json()
    assert data['title'] == '測試待辦事項1'
    assert data['completed'] is False
    assert 'id' in data


def test_get_todo(client):
    """測試取得待辦事項端點"""
    # 先建立一個待辦事項
    create_response = client.post('/todos',
                                 data=json.dumps({'title': '測試待辦事項2'}),
                                 content_type='application/json')
    created_todo = create_response.get_json()
    todo_id = created_todo['id']

    # 測試取得該待辦事項
    response = client.get(f'/todos/{todo_id}')
    assert response.status_code == 200
    data = response.get_json()
    assert data['id'] == todo_id
    assert data['title'] == '測試待辦事項2'


def test_get_nonexistent_todo(client):
    """測試取得不存在的待辦事項"""
    response = client.get('/todos/nonexistent-id')
    assert response.status_code == 404


def test_list_todos(client):
    """測試列出所有待辦事項端點"""
    # 建立幾個待辦事項
    client.post('/todos',
                data=json.dumps({'title': '待辦事項3'}),
                content_type='application/json')
    client.post('/todos',
                data=json.dumps({'title': '待辦事項4'}),
                content_type='application/json')

    # 測試列出所有待辦事項
    response = client.get('/todos')
    assert response.status_code == 200
    data = response.get_json()
    assert 'todos' in data
    assert len(data['todos']) == 2


def test_update_todo(client):
    """測試更新待辦事項端點"""
    # 先建立一個待辦事項
    create_response = client.post('/todos',
                                 data=json.dumps({'title': '原始標題'}),
                                 content_type='application/json')
    created_todo = create_response.get_json()
    todo_id = created_todo['id']

    # 測試更新標題
    response = client.patch(f'/todos/{todo_id}',
                           data=json.dumps({'title': '更新後標題'}),
                           content_type='application/json')
    assert response.status_code == 200
    data = response.get_json()
    assert data['title'] == '更新後標題'

    # 測試更新完成狀態
    response = client.patch(f'/todos/{todo_id}',
                           data=json.dumps({'completed': True}),
                           content_type='application/json')
    assert response.status_code == 200
    data = response.get_json()
    assert data['completed'] is True


def test_update_nonexistent_todo(client):
    """測試更新不存在的待辦事項"""
    response = client.patch('/todos/nonexistent-id',
                           data=json.dumps({'title': '新標題'}),
                           content_type='application/json')
    assert response.status_code == 404


def test_delete_todo(client):
    """測試刪除待辦事項端點"""
    # 先建立一個待辦事項
    create_response = client.post('/todos',
                                 data=json.dumps({'title': '要刪除的待辦事項'}),
                                 content_type='application/json')
    created_todo = create_response.get_json()
    todo_id = created_todo['id']

    # 測試刪除
    response = client.delete(f'/todos/{todo_id}')
    assert response.status_code == 204

    # 驗證已刪除
    get_response = client.get(f'/todos/{todo_id}')
    assert get_response.status_code == 404


def test_delete_nonexistent_todo(client):
    """測試刪除不存在的待辦事項"""
    response = client.delete('/todos/nonexistent-id')
    assert response.status_code == 404


def test_create_todo_validation_error(client):
    """測試建立待辦事項時的驗證錯誤"""
    # 測試空標題
    response = client.post('/todos',
                          data=json.dumps({'title': ''}),
                          content_type='application/json')
    assert response.status_code == 422

    # 測試缺少標題
    response = client.post('/todos',
                          data=json.dumps({}),
                          content_type='application/json')
    assert response.status_code == 422


def test_value_error_handler(client, monkeypatch):
    """測試 APIFlask 自定義 ValueError 錯誤處理器"""
    from src.adapter.composition.factory import create_app_use_cases

    # 模擬 repository 拋出 ValueError 的情況
    def mock_update_execute(todo_id, request):
        raise ValueError(f"Todo with id {todo_id} not found")

    # 取得 use cases 並 patch update use case
    use_cases = create_app_use_cases()
    monkeypatch.setattr(use_cases["update"], "execute", mock_update_execute)

    # 測試更新操作觸發 ValueError
    response = client.patch('/todos/test-id',
                           data=json.dumps({'title': '新標題'}),
                           content_type='application/json')

    # 驗證錯誤處理器將 ValueError 轉換為 404
    assert response.status_code == 404
    data = response.get_json()
    assert data['message'] == "Todo with id test-id not found"