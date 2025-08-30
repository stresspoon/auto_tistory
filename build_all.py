#!/usr/bin/env python3
"""
크로스 플랫폼 빌드 통합 스크립트
macOS와 Windows용 앱을 한 번에 빌드합니다.
"""

import os
import sys
import platform
import subprocess
from pathlib import Path

def detect_platform():
    """현재 플랫폼 감지"""
    system = platform.system().lower()
    if system == 'darwin':
        return 'macos'
    elif system == 'windows':
        return 'windows'
    elif system == 'linux':
        return 'linux'
    else:
        return 'unknown'

def build_for_current_platform():
    """현재 플랫폼용 빌드 실행"""
    current_platform = detect_platform()
    
    print(f"🖥️  현재 플랫폼: {current_platform}")
    print("=" * 50)
    
    if current_platform == 'macos':
        print("🍎 macOS 앱 빌드를 시작합니다...")
        subprocess.run([sys.executable, "build_macos.py"])
        
    elif current_platform == 'windows':
        print("🪟 Windows 실행파일 빌드를 시작합니다...")
        subprocess.run([sys.executable, "build_windows.py"])
        
    elif current_platform == 'linux':
        print("🐧 Linux AppImage 빌드를 시작합니다...")
        build_linux_appimage()
        
    else:
        print("❌ 지원하지 않는 플랫폼입니다.")
        return False
    
    return True

def build_linux_appimage():
    """Linux AppImage 빌드"""
    print("🐧 Linux AppImage 빌드 시작...")
    
    # PyInstaller로 실행파일 생성
    subprocess.run([
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--windowed",
        "--name", "AI_Tistory",
        "--add-data", "content_templates:content_templates",
        "--hidden-import", "openai",
        "--hidden-import", "httpx",
        "--hidden-import", "customtkinter",
        "modern_ui.py"
    ])
    
    # AppImage 구조 생성
    appdir = Path("AI_Tistory.AppDir")
    appdir.mkdir(exist_ok=True)
    
    # 필요한 디렉토리 생성
    (appdir / "usr" / "bin").mkdir(parents=True, exist_ok=True)
    (appdir / "usr" / "share" / "applications").mkdir(parents=True, exist_ok=True)
    (appdir / "usr" / "share" / "icons").mkdir(parents=True, exist_ok=True)
    
    # 실행파일 복사
    import shutil
    shutil.copy("dist/AI_Tistory", appdir / "usr" / "bin" / "AI_Tistory")
    
    # Desktop 파일 생성
    desktop_content = """[Desktop Entry]
Name=AI Tistory
Type=Application
Categories=Office;Network;
Exec=AI_Tistory
Icon=ai-tistory
Comment=AI 기반 티스토리 자동 포스팅
Comment[ko]=AI 기반 티스토리 자동 포스팅
Terminal=false
"""
    
    with open(appdir / "usr" / "share" / "applications" / "ai-tistory.desktop", "w") as f:
        f.write(desktop_content)
    
    # AppRun 스크립트 생성
    apprun_content = """#!/bin/bash
HERE="$(dirname "$(readlink -f "${0}")")"
export LD_LIBRARY_PATH="${HERE}/usr/lib:${LD_LIBRARY_PATH}"
exec "${HERE}/usr/bin/AI_Tistory" "$@"
"""
    
    apprun_path = appdir / "AppRun"
    with open(apprun_path, "w") as f:
        f.write(apprun_content)
    
    # 실행 권한 부여
    os.chmod(apprun_path, 0o755)
    
    print("✅ Linux AppImage 준비 완료")
    print("   appimagetool을 사용하여 AppImage를 생성할 수 있습니다:")
    print("   appimagetool AI_Tistory.AppDir AI_Tistory.AppImage")

def main():
    """메인 빌드 함수"""
    print("🚀 AI Tistory 크로스 플랫폼 빌드")
    print("=" * 50)
    
    # 필수 패키지 확인
    required_packages = ["pyinstaller", "pillow", "customtkinter", "openai", "httpx"]
    
    print("📦 필수 패키지 확인 중...")
    for package in required_packages:
        try:
            __import__(package)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ⚠️ {package} 설치 중...")
            subprocess.run([sys.executable, "-m", "pip", "install", package])
    
    print()
    
    # 현재 플랫폼용 빌드 실행
    if build_for_current_platform():
        print("\n" + "=" * 50)
        print("✅ 빌드가 성공적으로 완료되었습니다!")
        print("\n📌 다음 단계:")
        print("1. GitHub에 코드 푸시: git push origin main")
        print("2. GitHub에서 태그 생성: git tag v1.0.0 && git push --tags")
        print("3. GitHub Actions가 자동으로 모든 플랫폼용 빌드를 실행합니다")
    else:
        print("\n❌ 빌드 중 오류가 발생했습니다.")

if __name__ == "__main__":
    main()