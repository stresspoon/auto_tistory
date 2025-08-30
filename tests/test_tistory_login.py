"""
Tistory Login 단위 테스트
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock, MagicMock
from pathlib import Path
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tistory_login import TistoryLogin


class TestTistoryLogin:
    """티스토리 로그인 테스트"""
    
    @pytest.fixture
    def login_instance(self, tmp_path):
        """테스트용 로그인 인스턴스"""
        instance = TistoryLogin(str(tmp_path / "test_context"))
        return instance
    
    def test_initialization(self, login_instance):
        """초기화 테스트"""
        assert login_instance.context_path.exists()
        assert login_instance.context_file.name == "auth.json"
    
    @pytest.mark.asyncio
    @patch('playwright.async_api.async_playwright')
    async def test_login_with_saved_context(self, mock_playwright, login_instance):
        """저장된 컨텍스트로 로그인 테스트"""
        # 저장된 컨텍스트 파일 생성
        login_instance.context_file.touch()
        login_instance.context_file.write_text('{"cookies": []}')
        
        # Mock 설정
        mock_browser = AsyncMock()
        mock_context = AsyncMock()
        mock_page = AsyncMock()
        
        mock_playwright_instance = AsyncMock()
        mock_playwright_instance.chromium.launch = AsyncMock(return_value=mock_browser)
        mock_browser.new_context = AsyncMock(return_value=mock_context)
        mock_context.new_page = AsyncMock(return_value=mock_page)
        mock_context.storage_state = AsyncMock()
        
        mock_playwright.return_value.__aenter__ = AsyncMock(return_value=mock_playwright_instance)
        
        # 로그인 상태 확인 (이미 로그인됨)
        mock_page.wait_for_selector = AsyncMock()
        mock_page.goto = AsyncMock()
        
        # 테스트 실행
        with patch('builtins.input', return_value=''):
            await login_instance.login_with_context()
        
        # 검증
        mock_page.goto.assert_called_with("https://www.tistory.com/", wait_until="networkidle")
        mock_browser.close.assert_called_once()
    
    @pytest.mark.asyncio
    @patch('playwright.async_api.async_playwright')
    async def test_login_without_saved_context(self, mock_playwright, login_instance):
        """저장된 컨텍스트 없이 로그인 테스트"""
        # Mock 설정
        mock_browser = AsyncMock()
        mock_context = AsyncMock()
        mock_page = AsyncMock()
        
        mock_playwright_instance = AsyncMock()
        mock_playwright_instance.chromium.launch = AsyncMock(return_value=mock_browser)
        mock_browser.new_context = AsyncMock(return_value=mock_context)
        mock_context.new_page = AsyncMock(return_value=mock_page)
        mock_context.pages = [mock_page]
        
        mock_playwright.return_value.__aenter__ = AsyncMock(return_value=mock_playwright_instance)
        
        # 로그인 필요 상태
        mock_page.wait_for_selector = AsyncMock(side_effect=TimeoutError())
        mock_page.goto = AsyncMock()
        mock_page.click = AsyncMock()
        mock_page.wait_for_timeout = AsyncMock()
        mock_page.locator = MagicMock()
        mock_page.locator.return_value.count = AsyncMock(return_value=0)
        
        # 테스트 실행
        with patch('builtins.input', return_value=''):
            await login_instance.login_with_context()
        
        # 검증
        mock_page.goto.assert_called_with("https://www.tistory.com/", wait_until="networkidle")
    
    @pytest.mark.asyncio
    async def test_perform_login(self, login_instance):
        """수동 로그인 프로세스 테스트"""
        mock_page = AsyncMock()
        mock_context = AsyncMock()
        
        # Mock 설정
        mock_page.click = AsyncMock()
        mock_page.wait_for_timeout = AsyncMock()
        mock_page.locator = MagicMock()
        mock_page.locator.return_value.count = AsyncMock(return_value=1)  # 로그인 성공
        
        mock_context.pages = [mock_page]
        mock_context.storage_state = AsyncMock()
        
        # 테스트 실행
        await login_instance.perform_login(mock_page, mock_context)
        
        # 검증
        assert mock_page.wait_for_timeout.called
        mock_context.storage_state.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_after_login_actions(self, login_instance):
        """로그인 후 작업 테스트"""
        mock_page = AsyncMock()
        mock_page.goto = AsyncMock()
        
        await login_instance.after_login_actions(mock_page)
        
        mock_page.goto.assert_called_with("https://www.tistory.com/manage", wait_until="networkidle")
    
    @pytest.mark.asyncio
    async def test_clear_context(self, login_instance):
        """컨텍스트 삭제 테스트"""
        # 파일 생성
        login_instance.context_file.touch()
        assert login_instance.context_file.exists()
        
        # 삭제
        await login_instance.clear_context()
        
        # 검증
        assert not login_instance.context_file.exists()
    
    @pytest.mark.asyncio
    async def test_clear_context_no_file(self, login_instance, capsys):
        """파일이 없을 때 컨텍스트 삭제 테스트"""
        await login_instance.clear_context()
        
        captured = capsys.readouterr()
        assert "삭제할 로그인 정보가 없습니다" in captured.out


class TestTistoryLoginIntegration:
    """통합 테스트"""
    
    @pytest.mark.asyncio
    @pytest.mark.integration
    @patch('playwright.async_api.async_playwright')
    async def test_full_login_flow(self, mock_playwright, tmp_path):
        """전체 로그인 플로우 테스트"""
        login = TistoryLogin(str(tmp_path / "test_context"))
        
        # Mock 설정
        mock_browser = AsyncMock()
        mock_context = AsyncMock()
        mock_page = AsyncMock()
        
        mock_playwright_instance = AsyncMock()
        mock_playwright_instance.chromium.launch = AsyncMock(return_value=mock_browser)
        mock_browser.new_context = AsyncMock(return_value=mock_context)
        mock_context.new_page = AsyncMock(return_value=mock_page)
        mock_context.storage_state = AsyncMock()
        
        mock_playwright.return_value.__aenter__ = AsyncMock(return_value=mock_playwright_instance)
        
        # 페이지 동작 설정
        mock_page.goto = AsyncMock()
        mock_page.wait_for_selector = AsyncMock()
        
        # 테스트 실행
        with patch('builtins.input', return_value=''):
            await login.login_with_context()
        
        # 검증
        assert mock_page.goto.called
        assert mock_browser.close.called


if __name__ == '__main__':
    pytest.main([__file__, '-v'])