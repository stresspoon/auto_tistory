"""
애플리케이션 빌드 스크립트
PyInstaller를 사용한 실행 파일 생성
"""

import PyInstaller.__main__
import os
import shutil
from pathlib import Path

def build_app():
    """애플리케이션 빌드"""
    
    print("🔨 애플리케이션 빌드 시작...")
    
    # 빌드 설정
    app_name = "AI블로그자동화"
    main_script = "easy_blog_gui.py"
    
    # PyInstaller 옵션
    options = [
        main_script,
        '--name', app_name,
        '--onefile',  # 단일 실행 파일
        '--windowed',  # 콘솔 창 숨김 (GUI 앱)
        '--icon', 'icon.ico' if os.path.exists('icon.ico') else None,
        '--add-data', 'content_templates:content_templates',
        '--add-data', 'config:config',
        '--hidden-import', 'tiktoken_ext.openai_public',
        '--hidden-import', 'tiktoken_ext',
        '--collect-all', 'playwright',
        '--collect-all', 'openai',
        '--collect-all', 'tiktoken',
    ]
    
    # None 값 제거
    options = [opt for opt in options if opt is not None]
    
    try:
        # PyInstaller 실행
        PyInstaller.__main__.run(options)
        
        print("✅ 빌드 완료!")
        print(f"실행 파일 위치: dist/{app_name}")
        
        # 추가 파일 복사
        dist_path = Path(f"dist/{app_name}")
        if dist_path.exists():
            # README 복사
            if Path("README.md").exists():
                shutil.copy("README.md", dist_path.parent)
            
            # 설정 파일 템플릿 복사
            config_template = {
                "openai_api_key": "",
                "default_template": "tech_blog",
                "auto_upload": True
            }
            
            import json
            with open(dist_path.parent / "config_template.json", 'w', encoding='utf-8') as f:
                json.dump(config_template, f, ensure_ascii=False, indent=2)
            
            print("📁 추가 파일 복사 완료")
        
    except Exception as e:
        print(f"❌ 빌드 실패: {e}")
        return False
    
    return True

if __name__ == "__main__":
    build_app()