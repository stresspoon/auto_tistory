#!/usr/bin/env python3
"""
🚀 원클릭 실행 스크립트
가장 간단한 실행 방법
"""

import sys
import os

def main():
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║      🤖 AI 자동 블로그 시스템 v2.0                           ║
    ║                                                              ║
    ║      키워드만 입력하면:                                       ║
    ║      1. AI가 자동으로 글 작성                                ║
    ║      2. 티스토리에 자동 업로드                               ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    
    실행 방법을 선택하세요:
    
    1. 🎨 모던 UI (NEW!) - 세련된 다크 테마
    2. 🖥️  기본 GUI - 간단한 인터페이스
    3. 💻 터미널 모드 - 키보드로 빠르게
    4. 🔐 로그인만 - 티스토리 로그인
    
    선택 (1-4): """, end="")
    
    choice = input().strip()
    
    if choice == "1":
        print("\n🎨 모던 UI 시작...")
        from modern_ui import SplashScreen, ModernBlogUI
        splash = SplashScreen()
        splash.animate_loading()
        app = ModernBlogUI()
        app.run()
        
    elif choice == "2":
        print("\n🖥️ 기본 GUI 모드 시작...")
        from easy_blog_gui import QuickLauncher
        QuickLauncher.run()
        
    elif choice == "3":
        print("\n💻 터미널 모드 시작...")
        from auto_blog_system import SimpleUI
        ui = SimpleUI()
        ui.run()
        
    elif choice == "4":
        print("\n🔐 티스토리 로그인...")
        import asyncio
        from tistory_login import TistoryLogin
        
        tistory = TistoryLogin()
        asyncio.run(tistory.login_with_context())
        
    else:
        print("❌ 잘못된 선택입니다")
        sys.exit(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 종료합니다")
    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        input("\nEnter를 누르면 종료합니다...")