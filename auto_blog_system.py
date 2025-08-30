"""
완전 자동화 블로그 시스템
사용자는 키워드만 입력하면 AI가 글을 작성하고 티스토리에 자동 업로드
"""

import asyncio
import json
import os
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import schedule
import time
from ai_content_generator import AIContentGenerator
from tistory_auto_post import TistoryAutoPoster

class AutoBlogSystem:
    """완전 자동화 블로그 시스템"""
    
    def __init__(self):
        """시스템 초기화"""
        # 설정 파일 로드
        self.config_path = Path("config")
        self.config_path.mkdir(exist_ok=True)
        self.load_config()
        
        # AI 생성기 초기화
        self.ai_generator = AIContentGenerator(self.config.get("openai_api_key"))
        
        # 티스토리 포스터 초기화
        self.tistory_poster = TistoryAutoPoster()
        
        # 작업 큐
        self.queue_path = Path("automation_queue")
        self.queue_path.mkdir(exist_ok=True)
        
        # 히스토리
        self.history_path = Path("posting_history")
        self.history_path.mkdir(exist_ok=True)
    
    def load_config(self):
        """설정 로드"""
        config_file = self.config_path / "system_config.json"
        
        if config_file.exists():
            with open(config_file, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
        else:
            # 기본 설정
            self.config = {
                "openai_api_key": os.getenv("OPENAI_API_KEY", ""),
                "default_template": "tech_blog",
                "auto_upload": True,
                "schedule_enabled": False,
                "posting_times": ["09:00", "15:00", "20:00"],
                "max_posts_per_day": 3,
                "categories": {
                    "tech": "기술",
                    "lifestyle": "라이프스타일",
                    "review": "리뷰",
                    "tutorial": "튜토리얼"
                },
                "keyword_rules": {
                    "파이썬": {"template": "tutorial", "category": "tech"},
                    "리뷰": {"template": "review", "category": "review"},
                    "일상": {"template": "lifestyle", "category": "lifestyle"}
                }
            }
            self.save_config()
    
    def save_config(self):
        """설정 저장"""
        config_file = self.config_path / "system_config.json"
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, ensure_ascii=False, indent=2)
    
    async def process_keyword(self, keyword: str, 
                            template: Optional[str] = None,
                            auto_upload: bool = True) -> Dict:
        """
        키워드 처리 - AI 생성부터 업로드까지
        
        Args:
            keyword: 블로그 주제 키워드
            template: 템플릿 유형 (없으면 자동 선택)
            auto_upload: 자동 업로드 여부
            
        Returns:
            처리 결과
        """
        print(f"\n{'='*60}")
        print(f"🚀 자동 블로그 작성 시작: {keyword}")
        print(f"{'='*60}")
        
        result = {
            "keyword": keyword,
            "status": "processing",
            "started_at": datetime.now().isoformat()
        }
        
        try:
            # 1단계: 템플릿 자동 선택
            if not template:
                template = self._select_template(keyword)
            print(f"📝 템플릿: {template}")
            
            # 2단계: AI 컨텐츠 생성
            print(f"🤖 AI가 글을 작성 중입니다...")
            content_data = await self.ai_generator.generate_content(
                keyword=keyword,
                template_type=template,
                target_length=1000
            )
            
            if not content_data:
                raise Exception("컨텐츠 생성 실패")
            
            print(f"✅ 글 작성 완료: {content_data['title']}")
            result["content"] = content_data
            
            # 3단계: 자동 업로드
            if auto_upload and self.config.get("auto_upload", True):
                print(f"📤 티스토리에 업로드 중...")
                
                upload_result = await self.tistory_poster.create_post(
                    title=content_data["title"],
                    content=content_data["content"],
                    category=content_data.get("category"),
                    tags=content_data.get("tags"),
                    visibility="public"
                )
                
                if upload_result:
                    print(f"✅ 업로드 성공!")
                    result["uploaded"] = True
                else:
                    print(f"❌ 업로드 실패")
                    result["uploaded"] = False
            else:
                print(f"📁 업로드 건너뜀 (수동 모드)")
                result["uploaded"] = False
            
            # 4단계: 히스토리 저장
            self._save_history(result)
            
            result["status"] = "completed"
            result["completed_at"] = datetime.now().isoformat()
            
            print(f"\n🎉 전체 프로세스 완료!")
            print(f"{'='*60}\n")
            
        except Exception as e:
            print(f"❌ 오류 발생: {e}")
            result["status"] = "failed"
            result["error"] = str(e)
        
        return result
    
    def _select_template(self, keyword: str) -> str:
        """키워드 기반 템플릿 자동 선택"""
        keyword_lower = keyword.lower()
        
        # 키워드 규칙 확인
        for rule_keyword, rule_config in self.config.get("keyword_rules", {}).items():
            if rule_keyword in keyword_lower:
                return rule_config.get("template", "tech_blog")
        
        # 기본 템플릿
        return self.config.get("default_template", "tech_blog")
    
    def _save_history(self, result: Dict):
        """작업 히스토리 저장"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        history_file = self.history_path / f"post_{timestamp}.json"
        
        with open(history_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
    
    async def batch_process(self, keywords: List[str]):
        """여러 키워드 일괄 처리"""
        print(f"📚 {len(keywords)}개 키워드 일괄 처리 시작")
        
        results = []
        for i, keyword in enumerate(keywords, 1):
            print(f"\n[{i}/{len(keywords)}] 처리 중...")
            result = await self.process_keyword(keyword)
            results.append(result)
            
            # 다음 작업 전 대기
            if i < len(keywords):
                await asyncio.sleep(30)  # 30초 대기
        
        # 결과 요약
        success_count = sum(1 for r in results if r.get("status") == "completed")
        print(f"\n📊 일괄 처리 완료: {success_count}/{len(keywords)} 성공")
        
        return results
    
    def schedule_posting(self):
        """예약 포스팅 설정"""
        if not self.config.get("schedule_enabled", False):
            print("⚠️ 예약 포스팅이 비활성화되어 있습니다")
            return
        
        posting_times = self.config.get("posting_times", ["09:00"])
        
        for posting_time in posting_times:
            schedule.every().day.at(posting_time).do(self._scheduled_post)
        
        print(f"⏰ 예약 포스팅 설정: {', '.join(posting_times)}")
        
        while True:
            schedule.run_pending()
            time.sleep(60)  # 1분마다 체크
    
    def _scheduled_post(self):
        """예약된 포스트 실행"""
        # 큐에서 키워드 가져오기
        queue_files = list(self.queue_path.glob("*.json"))
        
        if queue_files:
            with open(queue_files[0], 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            keyword = data.get("keyword")
            
            # 비동기 실행
            asyncio.run(self.process_keyword(keyword))
            
            # 큐에서 제거
            queue_files[0].unlink()
    
    def add_to_queue(self, keyword: str, priority: int = 0):
        """키워드를 큐에 추가"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        queue_file = self.queue_path / f"queue_{priority:03d}_{timestamp}.json"
        
        data = {
            "keyword": keyword,
            "priority": priority,
            "added_at": datetime.now().isoformat()
        }
        
        with open(queue_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 큐에 추가됨: {keyword} (우선순위: {priority})")
    
    def process_queue(self):
        """큐 처리"""
        queue_files = sorted(self.queue_path.glob("*.json"))
        
        if not queue_files:
            print("📭 처리할 키워드가 없습니다")
            return
        
        print(f"📬 {len(queue_files)}개 키워드 처리 시작")
        
        keywords = []
        for queue_file in queue_files:
            with open(queue_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                keywords.append(data["keyword"])
            
            # 처리 후 제거
            queue_file.unlink()
        
        # 일괄 처리
        asyncio.run(self.batch_process(keywords))


class SimpleUI:
    """간단한 사용자 인터페이스"""
    
    def __init__(self):
        self.system = AutoBlogSystem()
    
    def run(self):
        """메인 실행"""
        print("""
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║     🤖 AI 자동 블로그 시스템 v2.0                        ║
║                                                          ║
║     키워드만 입력하면 자동으로:                           ║
║     1. AI가 글 작성 (GPT-4)                              ║
║     2. 티스토리에 업로드                                  ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
        """)
        
        # 로그인 상태 확인
        if not self.system.tistory_poster.context_file.exists():
            print("⚠️  티스토리 로그인이 필요합니다")
            print("먼저 'python tistory_login.py'를 실행하여 로그인하세요\n")
        
        # API 키 확인
        if not self.system.config.get("openai_api_key"):
            print("⚠️  OpenAI API 키가 필요합니다")
            api_key = input("API 키 입력: ").strip()
            self.system.config["openai_api_key"] = api_key
            self.system.save_config()
            self.system.ai_generator.api_key = api_key
            print("✅ API 키 저장됨\n")
        
        while True:
            print("\n" + "="*60)
            print("메뉴:")
            print("1. 🚀 키워드 입력 → 즉시 작성 & 업로드")
            print("2. 📚 여러 키워드 일괄 처리")
            print("3. ⏰ 예약 포스팅 설정")
            print("4. 📬 큐에 키워드 추가")
            print("5. 📊 히스토리 확인")
            print("6. ⚙️  설정 변경")
            print("0. 종료")
            print("="*60)
            
            choice = input("\n선택: ").strip()
            
            if choice == "1":
                self.quick_post()
            elif choice == "2":
                self.batch_post()
            elif choice == "3":
                self.schedule_setup()
            elif choice == "4":
                self.add_to_queue()
            elif choice == "5":
                self.show_history()
            elif choice == "6":
                self.change_settings()
            elif choice == "0":
                print("👋 종료합니다")
                break
            else:
                print("❌ 잘못된 선택입니다")
    
    def quick_post(self):
        """빠른 포스팅"""
        print("\n🚀 빠른 포스팅 모드")
        keyword = input("키워드 입력 (예: 파이썬 웹 스크래핑): ").strip()
        
        if keyword:
            print(f"\n처리 중... 잠시만 기다려주세요 (약 1-2분 소요)")
            result = asyncio.run(self.system.process_keyword(keyword))
            
            if result.get("status") == "completed":
                print(f"\n✅ 성공!")
                print(f"제목: {result['content']['title']}")
                print(f"태그: {', '.join(result['content']['tags'])}")
    
    def batch_post(self):
        """일괄 포스팅"""
        print("\n📚 일괄 포스팅 모드")
        print("키워드를 한 줄에 하나씩 입력하세요")
        print("입력을 마치려면 빈 줄에서 Enter를 누르세요")
        
        keywords = []
        while True:
            keyword = input(f"키워드 {len(keywords)+1}: ").strip()
            if not keyword:
                break
            keywords.append(keyword)
        
        if keywords:
            print(f"\n{len(keywords)}개 키워드 처리를 시작합니다")
            asyncio.run(self.system.batch_process(keywords))
    
    def schedule_setup(self):
        """예약 설정"""
        print("\n⏰ 예약 포스팅 설정")
        print("현재 상태:", "활성화" if self.system.config.get("schedule_enabled") else "비활성화")
        
        choice = input("활성화하시겠습니까? (y/n): ").strip().lower()
        if choice == 'y':
            self.system.config["schedule_enabled"] = True
            self.system.save_config()
            print("✅ 예약 포스팅이 활성화되었습니다")
            print("백그라운드에서 실행하려면 별도 프로세스로 실행하세요")
    
    def add_to_queue(self):
        """큐에 추가"""
        print("\n📬 큐에 키워드 추가")
        keyword = input("키워드: ").strip()
        priority = input("우선순위 (0-9, 기본값 0): ").strip()
        
        priority = int(priority) if priority.isdigit() else 0
        self.system.add_to_queue(keyword, priority)
    
    def show_history(self):
        """히스토리 표시"""
        print("\n📊 포스팅 히스토리")
        history_files = sorted(self.system.history_path.glob("*.json"), reverse=True)[:10]
        
        if not history_files:
            print("히스토리가 없습니다")
            return
        
        for history_file in history_files:
            with open(history_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            status = "✅" if data.get("status") == "completed" else "❌"
            keyword = data.get("keyword", "Unknown")
            title = data.get("content", {}).get("title", "N/A") if data.get("content") else "N/A"
            
            print(f"{status} {keyword} → {title}")
    
    def change_settings(self):
        """설정 변경"""
        print("\n⚙️ 설정")
        print(f"1. 기본 템플릿: {self.system.config.get('default_template')}")
        print(f"2. 자동 업로드: {'활성화' if self.system.config.get('auto_upload') else '비활성화'}")
        print(f"3. 일일 최대 포스트: {self.system.config.get('max_posts_per_day')}")
        
        choice = input("\n변경할 항목 (Enter로 취소): ").strip()
        
        if choice == "1":
            templates = ["tech_blog", "lifestyle", "review", "tutorial"]
            print("템플릿 선택:", ", ".join(templates))
            template = input("새 템플릿: ").strip()
            if template in templates:
                self.system.config["default_template"] = template
                self.system.save_config()
                print("✅ 변경됨")
        elif choice == "2":
            self.system.config["auto_upload"] = not self.system.config.get("auto_upload")
            self.system.save_config()
            print("✅ 변경됨")
        elif choice == "3":
            max_posts = input("새 값: ").strip()
            if max_posts.isdigit():
                self.system.config["max_posts_per_day"] = int(max_posts)
                self.system.save_config()
                print("✅ 변경됨")


if __name__ == "__main__":
    ui = SimpleUI()
    ui.run()