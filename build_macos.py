#!/usr/bin/env python3
"""
macOS 앱 빌드 스크립트
.app 번들과 DMG 파일을 생성합니다.
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path
import json

def build_macos_app():
    """macOS 앱 빌드"""
    
    print("🍎 macOS 앱 빌드 시작...")
    print("=" * 50)
    
    # 빌드 디렉토리 생성
    build_dir = Path("build")
    dist_dir = Path("dist")
    
    # 기존 빌드 정리
    if build_dir.exists():
        shutil.rmtree(build_dir)
    if dist_dir.exists():
        shutil.rmtree(dist_dir)
    
    # PyInstaller spec 파일 생성
    spec_content = """
# -*- mode: python ; coding: utf-8 -*-

a = Analysis(
    ['modern_ui.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('content_templates', 'content_templates'),
        ('.env', '.'),
    ],
    hiddenimports=[
        'openai',
        'httpx',
        'playwright',
        'customtkinter',
        'PIL',
        'asyncio',
        'dotenv',
        'tiktoken',
        'pydantic',
        'anyio',
        'sniffio',
        'certifi',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='AI Tistory',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=True,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/icon.icns',
)

app = BUNDLE(
    exe,
    name='AI Tistory.app',
    icon='assets/icon.icns',
    bundle_identifier='com.autotistory.app',
    version='1.0.0',
    info_plist={
        'NSHighResolutionCapable': True,
        'NSAppleScriptEnabled': False,
        'CFBundleDocumentTypes': [],
        'CFBundleName': 'AI Tistory',
        'CFBundleDisplayName': 'AI Tistory - 자동 블로그 포스팅',
        'CFBundleShortVersionString': '1.0.0',
        'CFBundleVersion': '1.0.0',
        'LSMinimumSystemVersion': '10.15.0',
        'NSHumanReadableCopyright': 'Copyright © 2024 AI Tistory. All rights reserved.',
        'NSRequiresAquaSystemAppearance': False,
    },
)
"""
    
    # spec 파일 저장
    spec_file = Path("AI_Tistory.spec")
    with open(spec_file, 'w') as f:
        f.write(spec_content)
    
    print("📝 Spec 파일 생성됨")
    
    # 아이콘 생성 (없으면 기본 아이콘 생성)
    assets_dir = Path("assets")
    assets_dir.mkdir(exist_ok=True)
    
    icon_path = assets_dir / "icon.icns"
    if not icon_path.exists():
        print("🎨 아이콘 생성 중...")
        create_default_icon(icon_path)
    
    # PyInstaller 실행
    print("📦 PyInstaller로 앱 빌드 중...")
    try:
        subprocess.run([
            sys.executable, "-m", "PyInstaller",
            "--clean",
            "--noconfirm",
            "AI_Tistory.spec"
        ], check=True)
        
        print("✅ 앱 빌드 성공!")
        
        # DMG 생성
        if shutil.which("create-dmg"):
            create_dmg()
        else:
            print("⚠️ create-dmg가 설치되지 않음. DMG 생성 건너뜀")
            print("   설치: brew install create-dmg")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 빌드 실패: {e}")
        return False
    
    print("\n" + "=" * 50)
    print("✅ macOS 앱 빌드 완료!")
    print(f"📁 앱 위치: dist/AI Tistory.app")
    
    return True

def create_default_icon(icon_path):
    """기본 아이콘 생성"""
    try:
        from PIL import Image, ImageDraw, ImageFont
        
        # 512x512 아이콘 생성
        size = 512
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # 그라데이션 배경
        for i in range(size):
            color = int(100 + (155 * i / size))
            draw.rectangle([(0, i), (size, i+1)], 
                          fill=(102, 126, 234, 255))
        
        # AI 텍스트
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 200)
        except:
            font = ImageFont.load_default()
        
        text = "AI"
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        x = (size - text_width) // 2
        y = (size - text_height) // 2 - 50
        
        draw.text((x, y), text, fill=(255, 255, 255, 255), font=font)
        
        # Tistory 텍스트
        try:
            font_small = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 60)
        except:
            font_small = ImageFont.load_default()
        
        text2 = "Tistory"
        bbox2 = draw.textbbox((0, 0), text2, font=font_small)
        text_width2 = bbox2[2] - bbox2[0]
        
        x2 = (size - text_width2) // 2
        y2 = y + text_height + 20
        
        draw.text((x2, y2), text2, fill=(255, 255, 255, 200), font=font_small)
        
        # PNG로 저장 후 icns로 변환
        png_path = icon_path.with_suffix('.png')
        img.save(png_path)
        
        # iconutil을 사용해 icns 생성
        iconset_path = icon_path.with_suffix('.iconset')
        iconset_path.mkdir(exist_ok=True)
        
        # 다양한 크기 생성
        sizes = [16, 32, 64, 128, 256, 512]
        for s in sizes:
            resized = img.resize((s, s), Image.Resampling.LANCZOS)
            resized.save(iconset_path / f"icon_{s}x{s}.png")
            resized.save(iconset_path / f"icon_{s}x{s}@2x.png")
        
        # icns 생성
        subprocess.run([
            "iconutil", "-c", "icns", 
            "-o", str(icon_path), 
            str(iconset_path)
        ], check=True)
        
        # 임시 파일 정리
        shutil.rmtree(iconset_path)
        png_path.unlink()
        
        print("✅ 아이콘 생성 완료")
        
    except Exception as e:
        print(f"⚠️ 아이콘 생성 실패: {e}")
        # 빈 icns 파일 생성
        icon_path.touch()

def create_dmg():
    """DMG 디스크 이미지 생성"""
    print("💿 DMG 생성 중...")
    
    try:
        subprocess.run([
            "create-dmg",
            "--volname", "AI Tistory",
            "--window-pos", "200", "120",
            "--window-size", "600", "400",
            "--icon-size", "100",
            "--icon", "AI Tistory.app", "150", "190",
            "--hide-extension", "AI Tistory.app",
            "--app-drop-link", "450", "190",
            "--no-internet-enable",
            "dist/AI_Tistory.dmg",
            "dist/AI Tistory.app"
        ], check=True)
        
        print("✅ DMG 생성 완료: dist/AI_Tistory.dmg")
        
    except subprocess.CalledProcessError as e:
        print(f"⚠️ DMG 생성 실패: {e}")

if __name__ == "__main__":
    # 필요한 패키지 설치 확인
    required = ["pyinstaller", "pillow"]
    
    for package in required:
        try:
            __import__(package)
        except ImportError:
            print(f"📦 {package} 설치 중...")
            subprocess.run([sys.executable, "-m", "pip", "install", package])
    
    build_macos_app()