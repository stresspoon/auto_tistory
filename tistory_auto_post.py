"""
티스토리 자동 포스팅 시스템
웹앱 또는 데스크톱 앱으로 배포 가능한 구조
"""

import asyncio
import json
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, List
from playwright.async_api import async_playwright, Page
from tistory_login import TistoryLogin

class TistoryAutoPoster(TistoryLogin):
    """티스토리 자동 포스팅 클래스"""
    
    def __init__(self, context_path: str = "browser_context"):
        super().__init__(context_path)
        self.posts_queue = Path("posts_queue")
        self.posts_queue.mkdir(exist_ok=True)
        
    async def create_post(self, 
                          title: str, 
                          content: str, 
                          category: Optional[str] = None,
                          tags: Optional[List[str]] = None,
                          visibility: str = "public",  # public, protected, private
                          schedule_time: Optional[datetime] = None) -> bool:
        """
        티스토리에 포스트 작성
        
        Args:
            title: 포스트 제목
            content: 포스트 내용 (HTML 지원)
            category: 카테고리 이름
            tags: 태그 리스트
            visibility: 공개 설정 (public/protected/private)
            schedule_time: 예약 발행 시간
        
        Returns:
            성공 여부
        """
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=False)
            
            # 저장된 컨텍스트로 로그인
            if not self.context_file.exists():
                print("❌ 로그인이 필요합니다. 먼저 tistory_login.py를 실행하세요.")
                return False
                
            context = await browser.new_context(
                storage_state=str(self.context_file),
                viewport={'width': 1920, 'height': 1080}
            )
            
            page = await context.new_page()
            
            try:
                # 블로그 관리 페이지로 이동
                print("📝 포스트 작성 페이지로 이동 중...")
                await page.goto("https://www.tistory.com/manage/post", wait_until="networkidle")
                
                # 글쓰기 버튼 클릭
                await page.click("a.btn_write, button.btn_write", timeout=10000)
                await page.wait_for_timeout(2000)
                
                # 새 탭이 열렸는지 확인
                pages = context.pages
                write_page = pages[-1] if len(pages) > 1 else page
                
                # 에디터가 로드될 때까지 대기
                await write_page.wait_for_selector("#editorContainer, .editor-container, [contenteditable=true]", timeout=15000)
                
                # 제목 입력
                print(f"✍️ 제목 입력: {title}")
                title_selectors = [
                    "input[name='title']",
                    "input.inp_title",
                    "#title",
                    "input[placeholder*='제목']"
                ]
                
                for selector in title_selectors:
                    try:
                        await write_page.fill(selector, title, timeout=3000)
                        break
                    except:
                        continue
                
                # 카테고리 선택
                if category:
                    print(f"📁 카테고리 선택: {category}")
                    try:
                        await write_page.click("button.btn_category, .category-selector")
                        await write_page.wait_for_timeout(1000)
                        await write_page.click(f"text={category}")
                    except:
                        print("⚠️ 카테고리 선택 실패")
                
                # 내용 입력
                print("📄 내용 입력 중...")
                content_selectors = [
                    "[contenteditable=true]",
                    ".editor-content",
                    "#editorContainer",
                    "iframe.editor"
                ]
                
                for selector in content_selectors:
                    try:
                        element = await write_page.query_selector(selector)
                        if element:
                            if "iframe" in selector:
                                # iframe인 경우
                                frame = await element.content_frame()
                                await frame.click("body")
                                await frame.type("body", content)
                            else:
                                # contenteditable 요소
                                await element.click()
                                await write_page.keyboard.type(content)
                            break
                    except:
                        continue
                
                # 태그 입력
                if tags:
                    print(f"🏷️ 태그 입력: {', '.join(tags)}")
                    try:
                        tag_input = await write_page.query_selector("input[name='tag'], input.inp_tag")
                        if tag_input:
                            for tag in tags:
                                await tag_input.type(tag)
                                await write_page.keyboard.press("Enter")
                                await write_page.wait_for_timeout(500)
                    except:
                        print("⚠️ 태그 입력 실패")
                
                # 공개 설정
                if visibility != "public":
                    print(f"🔒 공개 설정: {visibility}")
                    try:
                        await write_page.click(".btn_visibility, .visibility-selector")
                        await write_page.wait_for_timeout(1000)
                        
                        if visibility == "protected":
                            await write_page.click("text=보호")
                        elif visibility == "private":
                            await write_page.click("text=비공개")
                    except:
                        print("⚠️ 공개 설정 실패")
                
                # 예약 발행 설정
                if schedule_time:
                    print(f"⏰ 예약 발행: {schedule_time}")
                    try:
                        await write_page.click(".btn_schedule, text=예약")
                        await write_page.wait_for_timeout(1000)
                        # 날짜/시간 입력 로직 추가 필요
                    except:
                        print("⚠️ 예약 발행 설정 실패")
                
                # 발행 버튼 클릭
                print("🚀 포스트 발행 중...")
                publish_selectors = [
                    "button.btn_publish",
                    "button.btn_save",
                    "button:has-text('발행')",
                    "button:has-text('완료')"
                ]
                
                for selector in publish_selectors:
                    try:
                        await write_page.click(selector, timeout=5000)
                        break
                    except:
                        continue
                
                # 발행 확인
                await write_page.wait_for_timeout(3000)
                
                # 발행 완료 확인
                if "tistory.com/manage" in write_page.url or "발행되었습니다" in await write_page.content():
                    print("✅ 포스트가 성공적으로 발행되었습니다!")
                    return True
                else:
                    print("⚠️ 발행 상태를 확인할 수 없습니다.")
                    return False
                    
            except Exception as e:
                print(f"❌ 포스트 작성 중 오류 발생: {e}")
                return False
                
            finally:
                await browser.close()
    
    async def bulk_upload(self, posts: List[Dict]):
        """
        여러 포스트 일괄 업로드
        
        Args:
            posts: 포스트 정보 리스트
        """
        print(f"📚 {len(posts)}개의 포스트 업로드 시작...")
        
        success_count = 0
        for i, post in enumerate(posts, 1):
            print(f"\n[{i}/{len(posts)}] 포스트 처리 중...")
            
            result = await self.create_post(
                title=post.get('title', ''),
                content=post.get('content', ''),
                category=post.get('category'),
                tags=post.get('tags'),
                visibility=post.get('visibility', 'public'),
                schedule_time=post.get('schedule_time')
            )
            
            if result:
                success_count += 1
                print(f"✅ 성공: {post.get('title')}")
            else:
                print(f"❌ 실패: {post.get('title')}")
            
            # 다음 포스트 전 대기
            if i < len(posts):
                await asyncio.sleep(5)
        
        print(f"\n📊 업로드 완료: {success_count}/{len(posts)} 성공")
    
    def save_post_queue(self, post: Dict):
        """포스트를 큐에 저장"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        queue_file = self.posts_queue / f"post_{timestamp}.json"
        
        with open(queue_file, 'w', encoding='utf-8') as f:
            json.dump(post, f, ensure_ascii=False, indent=2)
        
        print(f"💾 포스트가 큐에 저장되었습니다: {queue_file}")
    
    async def process_queue(self):
        """큐에 있는 포스트들을 처리"""
        queue_files = list(self.posts_queue.glob("post_*.json"))
        
        if not queue_files:
            print("📭 처리할 포스트가 없습니다.")
            return
        
        print(f"📬 {len(queue_files)}개의 포스트를 처리합니다...")
        
        for queue_file in queue_files:
            with open(queue_file, 'r', encoding='utf-8') as f:
                post = json.load(f)
            
            result = await self.create_post(**post)
            
            if result:
                # 성공하면 큐에서 제거
                queue_file.unlink()
                print(f"✅ 큐에서 제거: {queue_file.name}")
            else:
                print(f"❌ 다음에 재시도: {queue_file.name}")
            
            await asyncio.sleep(5)

# 사용 예제
async def main():
    """메인 실행 함수"""
    poster = TistoryAutoPoster()
    
    # 단일 포스트 작성 예제
    await poster.create_post(
        title="자동으로 작성된 포스트",
        content="""
        <h2>이것은 자동으로 작성된 포스트입니다</h2>
        <p>Playwright를 사용하여 자동으로 업로드되었습니다.</p>
        <ul>
            <li>자동 로그인</li>
            <li>자동 포스트 작성</li>
            <li>자동 발행</li>
        </ul>
        """,
        tags=["자동화", "파이썬", "티스토리"],
        visibility="public"
    )
    
    # 여러 포스트 일괄 업로드 예제
    posts = [
        {
            "title": "포스트 1",
            "content": "첫 번째 포스트 내용",
            "tags": ["테스트"]
        },
        {
            "title": "포스트 2", 
            "content": "두 번째 포스트 내용",
            "tags": ["테스트"],
            "visibility": "private"
        }
    ]
    
    # await poster.bulk_upload(posts)
    
    # 큐 처리 예제
    # await poster.process_queue()

if __name__ == "__main__":
    asyncio.run(main())