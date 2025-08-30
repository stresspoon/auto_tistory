"""
Tistory 자동 로그인 스크립트
Playwright를 사용하여 Tistory 로그인을 자동화하고 브라우저 컨텍스트를 저장합니다.
"""

import asyncio
import os
from pathlib import Path
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError

class TistoryLogin:
    def __init__(self, context_path: str = "browser_context"):
        """
        Tistory 로그인 자동화 클래스
        
        Args:
            context_path: 브라우저 컨텍스트 저장 경로
        """
        self.context_path = Path(context_path)
        self.context_file = self.context_path / "auth.json"
        
        # 컨텍스트 디렉토리 생성
        self.context_path.mkdir(exist_ok=True)
        
    async def login_with_context(self):
        """저장된 컨텍스트로 자동 로그인 시도"""
        async with async_playwright() as p:
            # 브라우저 실행 (headless=False로 UI 표시)
            browser = await p.chromium.launch(
                headless=False,
                args=['--start-maximized']
            )
            
            # 저장된 컨텍스트가 있으면 로드
            if self.context_file.exists():
                print("✅ 저장된 로그인 정보를 불러옵니다...")
                context = await browser.new_context(
                    storage_state=str(self.context_file),
                    viewport={'width': 1920, 'height': 1080}
                )
            else:
                print("⚠️  저장된 로그인 정보가 없습니다. 새로 로그인합니다...")
                context = await browser.new_context(
                    viewport={'width': 1920, 'height': 1080}
                )
            
            page = await context.new_page()
            
            try:
                # Tistory 메인 페이지로 이동
                print("🌐 Tistory 페이지로 이동 중...")
                await page.goto("https://www.tistory.com/", wait_until="networkidle")
                
                # 로그인 상태 확인 (프로필 메뉴가 있는지 체크)
                try:
                    await page.wait_for_selector(".btn_menu_my", timeout=3000)
                    print("✅ 이미 로그인되어 있습니다!")
                    
                    # 현재 컨텍스트 저장 (업데이트)
                    await context.storage_state(path=str(self.context_file))
                    print(f"💾 브라우저 컨텍스트가 {self.context_file}에 저장되었습니다.")
                    
                    # 로그인 성공 후 작업 수행 가능
                    await self.after_login_actions(page)
                    
                except PlaywrightTimeoutError:
                    # 로그인이 필요한 경우
                    print("🔐 로그인이 필요합니다...")
                    await self.perform_login(page, context)
                    
            except Exception as e:
                print(f"❌ 오류 발생: {e}")
                
            finally:
                # 브라우저 종료 전 대기 (디버깅용)
                print("\n⏸️  브라우저를 닫으려면 Enter를 누르세요...")
                input()
                await browser.close()
    
    async def perform_login(self, page, context):
        """수동 로그인 프로세스 수행"""
        try:
            # "카카오계정으로 시작하기" 버튼 찾기 및 클릭
            print("🔍 '카카오계정으로 시작하기' 버튼을 찾는 중...")
            
            # 여러 가능한 셀렉터 시도
            login_button_selectors = [
                "span.txt_login:has-text('카카오계정으로 시작하기')",
                "button:has-text('카카오계정으로 시작하기')",
                "a:has-text('카카오계정으로 시작하기')",
                ".btn_login",
                "[class*='login']"
            ]
            
            clicked = False
            for selector in login_button_selectors:
                try:
                    await page.click(selector, timeout=5000)
                    clicked = True
                    print("✅ '카카오계정으로 시작하기' 버튼을 클릭했습니다.")
                    break
                except:
                    continue
            
            if not clicked:
                print("⚠️  자동으로 버튼을 찾을 수 없습니다. 수동으로 클릭해주세요.")
            
            # 새 창/탭 대기
            await page.wait_for_timeout(2000)
            
            # 모든 페이지 가져오기
            pages = context.pages
            kakao_page = pages[-1] if len(pages) > 1 else page
            
            # 카카오 로그인 페이지에서 "카카오계정으로 로그인" 버튼 클릭
            try:
                print("🔍 '카카오계정으로 로그인' 버튼을 찾는 중...")
                kakao_login_selectors = [
                    "span.txt_login:has-text('카카오계정으로 로그인')",
                    "button:has-text('카카오계정으로 로그인')",
                    "a:has-text('카카오계정으로 로그인')",
                    ".btn_login_kakao"
                ]
                
                for selector in kakao_login_selectors:
                    try:
                        await kakao_page.click(selector, timeout=5000)
                        print("✅ '카카오계정으로 로그인' 버튼을 클릭했습니다.")
                        break
                    except:
                        continue
            except:
                print("⚠️  카카오 로그인 버튼을 자동으로 찾을 수 없습니다.")
            
            # 수동 로그인 대기
            print("\n" + "="*50)
            print("📝 이제 수동으로 로그인을 완료해주세요:")
            print("1. 카카오 계정 정보를 입력하세요")
            print("2. 로그인을 완료하세요")
            print("3. Tistory 메인 페이지로 돌아올 때까지 기다려주세요")
            print("="*50)
            
            # 로그인 완료 대기 (최대 5분)
            print("\n⏳ 로그인 완료를 기다리는 중... (최대 5분)")
            
            # 원래 페이지에서 로그인 완료 확인
            login_success = False
            for i in range(60):  # 5초씩 60번 = 5분
                try:
                    # 프로필 메뉴 또는 로그인 성공 표시 확인
                    if await page.locator(".btn_menu_my").count() > 0:
                        login_success = True
                        break
                    if await page.locator(".ico_profile").count() > 0:
                        login_success = True
                        break
                except:
                    pass
                
                await page.wait_for_timeout(5000)
                
                # 진행 상황 표시
                if i % 6 == 0:  # 30초마다
                    remaining = 300 - (i * 5)
                    print(f"⏳ 남은 시간: {remaining}초...")
            
            if login_success:
                print("✅ 로그인에 성공했습니다!")
                
                # 브라우저 컨텍스트 저장
                await context.storage_state(path=str(self.context_file))
                print(f"💾 브라우저 컨텍스트가 {self.context_file}에 저장되었습니다.")
                print("🎉 다음부터는 자동으로 로그인됩니다!")
                
                # 로그인 후 작업 수행
                await self.after_login_actions(page)
            else:
                print("❌ 로그인 시간이 초과되었습니다. 다시 시도해주세요.")
                
        except Exception as e:
            print(f"❌ 로그인 중 오류 발생: {e}")
    
    async def after_login_actions(self, page):
        """로그인 후 수행할 작업들"""
        print("\n🚀 로그인 후 작업을 수행합니다...")
        
        # 예시: 블로그 관리 페이지로 이동
        try:
            await page.goto("https://www.tistory.com/manage", wait_until="networkidle")
            print("✅ 블로그 관리 페이지로 이동했습니다.")
            
            # 추가 작업을 여기에 구현
            # 예: 포스트 작성, 통계 확인 등
            
        except Exception as e:
            print(f"⚠️  추가 작업 중 오류: {e}")
    
    async def clear_context(self):
        """저장된 컨텍스트 삭제"""
        if self.context_file.exists():
            os.remove(self.context_file)
            print("🗑️  저장된 로그인 정보가 삭제되었습니다.")
        else:
            print("ℹ️  삭제할 로그인 정보가 없습니다.")

async def main():
    """메인 실행 함수"""
    print("🚀 Tistory 자동 로그인 시작")
    print("-" * 50)
    
    # TistoryLogin 인스턴스 생성
    tistory = TistoryLogin()
    
    # 옵션 선택
    print("\n옵션을 선택하세요:")
    print("1. 로그인 (자동/수동)")
    print("2. 저장된 로그인 정보 삭제")
    
    choice = input("\n선택 (1 또는 2): ").strip()
    
    if choice == "1":
        await tistory.login_with_context()
    elif choice == "2":
        await tistory.clear_context()
    else:
        print("❌ 잘못된 선택입니다.")

if __name__ == "__main__":
    # 이벤트 루프 실행
    asyncio.run(main())