"""
FastAPI 통합 테스트
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, Mock, AsyncMock
import json
import sys
import os
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from web_app import app, poster, tasks_db


@pytest.fixture
def client():
    """테스트 클라이언트"""
    return TestClient(app)


@pytest.fixture
def mock_poster(tmp_path):
    """Mock TistoryAutoPoster"""
    with patch('web_app.poster') as mock:
        mock.context_file = tmp_path / "auth.json"
        mock.context_file.touch()
        mock.posts_queue = tmp_path / "queue"
        mock.posts_queue.mkdir(exist_ok=True)
        yield mock


class TestAPIEndpoints:
    """API 엔드포인트 테스트"""
    
    def test_root_endpoint(self, client):
        """루트 엔드포인트 테스트"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "active"
        assert "티스토리 자동 포스팅 API" in data["service"]
    
    def test_auth_status_logged_in(self, client, mock_poster):
        """로그인 상태 확인 테스트"""
        response = client.get("/auth/status")
        assert response.status_code == 200
        data = response.json()
        assert data["logged_in"] is True
        assert "로그인되어 있습니다" in data["message"]
    
    def test_auth_status_not_logged_in(self, client, mock_poster):
        """미로그인 상태 확인 테스트"""
        mock_poster.context_file.unlink()
        response = client.get("/auth/status")
        assert response.status_code == 200
        data = response.json()
        assert data["logged_in"] is False
        assert "로그인이 필요합니다" in data["message"]
    
    def test_auth_login(self, client):
        """로그인 엔드포인트 테스트"""
        response = client.post("/auth/login")
        assert response.status_code == 200
        data = response.json()
        assert "로컬 클라이언트에서 실행해주세요" in data["message"]
    
    @patch('web_app.process_post_task')
    def test_create_post(self, mock_process, client, mock_poster):
        """포스트 작성 테스트"""
        post_data = {
            "title": "테스트 포스트",
            "content": "테스트 내용",
            "tags": ["test", "api"],
            "visibility": "public"
        }
        
        response = client.post("/posts/create", json=post_data)
        assert response.status_code == 200
        data = response.json()
        assert "task_id" in data
        assert data["status"] == "pending"
    
    def test_create_post_not_logged_in(self, client, mock_poster):
        """미로그인 상태에서 포스트 작성 시도"""
        mock_poster.context_file.unlink()
        
        post_data = {
            "title": "테스트",
            "content": "내용"
        }
        
        response = client.post("/posts/create", json=post_data)
        assert response.status_code == 401
        assert "로그인이 필요합니다" in response.json()["detail"]
    
    def test_get_task_status(self, client):
        """작업 상태 조회 테스트"""
        # 작업 추가
        task_id = "test-task-123"
        tasks_db[task_id] = {
            "status": "completed",
            "message": "작업 완료"
        }
        
        response = client.get(f"/posts/status/{task_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "completed"
        assert data["message"] == "작업 완료"
    
    def test_get_task_status_not_found(self, client):
        """존재하지 않는 작업 상태 조회"""
        response = client.get("/posts/status/nonexistent")
        assert response.status_code == 404
        assert "작업을 찾을 수 없습니다" in response.json()["detail"]
    
    @patch('web_app.process_bulk_task')
    def test_bulk_upload(self, mock_process, client, mock_poster):
        """일괄 업로드 테스트"""
        posts = [
            {"title": "포스트1", "content": "내용1"},
            {"title": "포스트2", "content": "내용2"}
        ]
        
        response = client.post("/posts/bulk", json=posts)
        assert response.status_code == 200
        data = response.json()
        assert "task_id" in data
        assert "2개 포스트 업로드" in data["message"]
    
    def test_list_queue(self, client, mock_poster):
        """큐 목록 조회 테스트"""
        # 큐에 파일 추가
        queue_file = mock_poster.posts_queue / "post_test.json"
        queue_file.write_text(json.dumps({
            "title": "큐 테스트",
            "content": "내용"
        }))
        
        response = client.get("/queue/list")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert len(data["posts"]) == 1
        assert data["posts"][0]["title"] == "큐 테스트"
    
    def test_list_queue_empty(self, client, mock_poster):
        """빈 큐 조회 테스트"""
        response = client.get("/queue/list")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert data["posts"] == []
    
    @patch('web_app.poster.process_queue')
    def test_process_queue(self, mock_process, client, mock_poster):
        """큐 처리 테스트"""
        # 큐에 파일 추가
        queue_file = mock_poster.posts_queue / "post_test.json"
        queue_file.write_text('{"title": "test"}')
        
        response = client.post("/queue/process")
        assert response.status_code == 200
        data = response.json()
        assert "task_id" in data
        assert "1개 포스트 처리가 시작되었습니다" in data["message"]
    
    def test_process_queue_empty(self, client, mock_poster):
        """빈 큐 처리 시도"""
        response = client.post("/queue/process")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert "처리할 포스트가 없습니다" in data["message"]


class TestBackgroundTasks:
    """백그라운드 작업 테스트"""
    
    @pytest.mark.asyncio
    async def test_process_post_task_success(self, mock_poster):
        """포스트 작성 백그라운드 작업 성공"""
        from web_app import process_post_task
        
        task_id = "test-task"
        post_data = {
            "title": "테스트",
            "content": "내용"
        }
        
        mock_poster.create_post = AsyncMock(return_value=True)
        
        tasks_db[task_id] = {"status": "pending"}
        
        await process_post_task(task_id, post_data)
        
        assert tasks_db[task_id]["status"] == "completed"
        assert "성공적으로 발행되었습니다" in tasks_db[task_id]["message"]
    
    @pytest.mark.asyncio
    async def test_process_post_task_failure(self, mock_poster):
        """포스트 작성 백그라운드 작업 실패"""
        from web_app import process_post_task
        
        task_id = "test-task"
        post_data = {"title": "테스트", "content": "내용"}
        
        mock_poster.create_post = AsyncMock(return_value=False)
        
        tasks_db[task_id] = {"status": "pending"}
        
        await process_post_task(task_id, post_data)
        
        assert tasks_db[task_id]["status"] == "failed"
        assert "실패했습니다" in tasks_db[task_id]["message"]
    
    @pytest.mark.asyncio
    async def test_process_bulk_task(self, mock_poster):
        """일괄 업로드 백그라운드 작업"""
        from web_app import process_bulk_task
        
        task_id = "bulk-task"
        posts_data = [
            {"title": "포스트1", "content": "내용1"},
            {"title": "포스트2", "content": "내용2"}
        ]
        
        mock_poster.create_post = AsyncMock(side_effect=[True, False])
        
        tasks_db[task_id] = {
            "status": "pending",
            "total": 2,
            "completed": 0
        }
        
        await process_bulk_task(task_id, posts_data)
        
        assert tasks_db[task_id]["status"] == "completed"
        assert tasks_db[task_id]["completed"] == 1
        assert "1/2 포스트 발행 완료" in tasks_db[task_id]["message"]


if __name__ == '__main__':
    pytest.main([__file__, '-v'])