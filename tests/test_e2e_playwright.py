"""
E2E Playwright 테스트
브라우저 자동화 및 UI 테스트
"""

import pytest
from playwright.sync_api import Page, expect
import sys
import os
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestTistoryE2E:
    """티스토리 E2E 테스트"""
    
    @pytest.fixture(scope="function")
    def page(self, browser):
        """테스트용 페이지"""
        page = browser.new_page()
        yield page
        page.close()
    
    def test_tistory_homepage_loads(self, page: Page):
        """티스토리 홈페이지 로딩 테스트"""
        page.goto("https://www.tistory.com")
        
        # 페이지 타이틀 확인
        expect(page).to_have_title("티스토리")
        
        # 로그인 버튼 존재 확인
        login_button = page.locator("text=카카오계정으로 시작하기")
        expect(login_button).to_be_visible()
    
    def test_navigation_to_login(self, page: Page):
        """로그인 페이지 네비게이션 테스트"""
        page.goto("https://www.tistory.com")
        
        # 로그인 버튼 클릭
        page.click("text=카카오계정으로 시작하기")
        
        # 카카오 로그인 페이지로 이동 확인
        page.wait_for_url("**/accounts.kakao.com/**", timeout=10000)
        
        # 카카오 로그인 폼 존재 확인
        expect(page.locator("#loginId--1")).to_be_visible()
    
    @pytest.mark.parametrize("viewport", [
        {"width": 1920, "height": 1080},  # Desktop
        {"width": 768, "height": 1024},   # Tablet
        {"width": 375, "height": 812}     # Mobile
    ])
    def test_responsive_design(self, browser, viewport):
        """반응형 디자인 테스트"""
        context = browser.new_context(viewport=viewport)
        page = context.new_page()
        
        page.goto("https://www.tistory.com")
        
        # 모든 뷰포트에서 메인 콘텐츠 표시 확인
        main_content = page.locator("main, .main, #main").first
        expect(main_content).to_be_visible()
        
        page.close()
        context.close()
    
    def test_accessibility(self, page: Page):
        """접근성 테스트"""
        page.goto("https://www.tistory.com")
        
        # 키보드 네비게이션 테스트
        page.keyboard.press("Tab")
        page.keyboard.press("Tab")
        
        # 포커스된 요소 확인
        focused = page.evaluate("() => document.activeElement.tagName")
        assert focused in ["A", "BUTTON", "INPUT"]
        
        # ARIA 속성 확인
        buttons = page.locator("button").all()
        for button in buttons[:5]:  # 처음 5개만 테스트
            aria_label = button.get_attribute("aria-label")
            text = button.inner_text()
            assert aria_label or text, "버튼에 접근성 레이블이 필요합니다"


class TestModernUIE2E:
    """모던 UI E2E 테스트"""
    
    @pytest.fixture(scope="function")
    def app_page(self, page: Page):
        """앱 페이지 설정"""
        # 로컬 앱 실행 가정
        page.goto("http://localhost:8501")  # Streamlit 기본 포트
        yield page
    
    @pytest.mark.skip(reason="로컬 앱 실행 필요")
    def test_dashboard_loads(self, app_page: Page):
        """대시보드 로딩 테스트"""
        # 대시보드 요소 확인
        expect(app_page.locator("text=대시보드")).to_be_visible()
        expect(app_page.locator("text=오늘 포스트")).to_be_visible()
        expect(app_page.locator("text=빠른 작성")).to_be_visible()
    
    @pytest.mark.skip(reason="로컬 앱 실행 필요")
    def test_quick_post_workflow(self, app_page: Page):
        """빠른 포스트 작성 워크플로우 테스트"""
        # 키워드 입력
        keyword_input = app_page.locator("input[placeholder*='키워드']")
        keyword_input.fill("테스트 키워드")
        
        # 작성 버튼 클릭
        app_page.click("text=즉시 작성")
        
        # 진행 표시 확인
        expect(app_page.locator("text=처리 중")).to_be_visible(timeout=5000)
    
    @pytest.mark.skip(reason="로컬 앱 실행 필요")
    def test_navigation(self, app_page: Page):
        """네비게이션 테스트"""
        # 새 포스트 페이지로 이동
        app_page.click("text=새 포스트")
        expect(app_page.locator("text=새 포스트 작성")).to_be_visible()
        
        # 히스토리 페이지로 이동
        app_page.click("text=히스토리")
        expect(app_page.locator("text=포스팅 히스토리")).to_be_visible()
        
        # 설정 페이지로 이동
        app_page.click("text=설정")
        expect(app_page.locator("text=API 설정")).to_be_visible()


class TestPerformance:
    """성능 테스트"""
    
    def test_page_load_performance(self, page: Page):
        """페이지 로드 성능 테스트"""
        # 성능 메트릭 수집
        page.goto("https://www.tistory.com")
        
        metrics = page.evaluate("""() => {
            const timing = performance.timing;
            return {
                domContentLoaded: timing.domContentLoadedEventEnd - timing.navigationStart,
                loadComplete: timing.loadEventEnd - timing.navigationStart
            }
        }""")
        
        # 성능 기준 (밀리초)
        assert metrics["domContentLoaded"] < 3000, "DOM 로드 시간이 3초를 초과합니다"
        assert metrics["loadComplete"] < 5000, "전체 로드 시간이 5초를 초과합니다"
    
    def test_api_response_time(self, page: Page):
        """API 응답 시간 테스트"""
        responses = []
        
        # 네트워크 응답 모니터링
        page.on("response", lambda response: responses.append(response))
        
        page.goto("https://www.tistory.com")
        page.wait_for_load_state("networkidle")
        
        # API 응답 시간 확인
        api_responses = [r for r in responses if "/api/" in r.url]
        
        for response in api_responses[:5]:  # 처음 5개 API 호출만 테스트
            timing = response.request.timing
            if timing:
                assert timing["responseEnd"] < 2000, f"API 응답이 2초를 초과: {response.url}"


class TestVisualRegression:
    """시각적 회귀 테스트"""
    
    @pytest.fixture
    def screenshots_dir(self):
        """스크린샷 디렉토리"""
        dir_path = Path("tests/screenshots")
        dir_path.mkdir(exist_ok=True)
        return dir_path
    
    def test_homepage_visual(self, page: Page, screenshots_dir):
        """홈페이지 시각적 테스트"""
        page.goto("https://www.tistory.com")
        page.wait_for_load_state("networkidle")
        
        # 스크린샷 캡처
        screenshot_path = screenshots_dir / "homepage.png"
        page.screenshot(path=str(screenshot_path), full_page=True)
        
        assert screenshot_path.exists(), "스크린샷 생성 실패"
    
    @pytest.mark.parametrize("theme", ["light", "dark"])
    def test_theme_visual(self, page: Page, screenshots_dir, theme):
        """테마별 시각적 테스트"""
        # 테마 설정 (앱에 따라 구현)
        page.goto("https://www.tistory.com")
        
        # 테마 적용 (예시)
        if theme == "dark":
            page.evaluate("document.body.classList.add('dark-theme')")
        
        # 스크린샷
        screenshot_path = screenshots_dir / f"theme_{theme}.png"
        page.screenshot(path=str(screenshot_path))
        
        assert screenshot_path.exists()


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--headed'])  # --headed로 브라우저 표시