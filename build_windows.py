#!/usr/bin/env python3
"""
Windows 실행파일 빌드 스크립트
.exe 파일과 설치 프로그램을 생성합니다.
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def build_windows_exe():
    """Windows 실행파일 빌드"""
    
    print("🪟 Windows 실행파일 빌드 시작...")
    print("=" * 50)
    
    # 빌드 디렉토리 정리
    build_dir = Path("build")
    dist_dir = Path("dist")
    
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
    optimize=2,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='AI_Tistory',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/icon.ico',
    version='version_info.txt'
)
"""
    
    # spec 파일 저장
    spec_file = Path("AI_Tistory_Windows.spec")
    with open(spec_file, 'w', encoding='utf-8') as f:
        f.write(spec_content)
    
    print("📝 Spec 파일 생성 완료")
    
    # 버전 정보 파일 생성
    create_version_info()
    
    # 아이콘 생성
    assets_dir = Path("assets")
    assets_dir.mkdir(exist_ok=True)
    
    icon_path = assets_dir / "icon.ico"
    if not icon_path.exists():
        print("🎨 Windows 아이콘 생성 중...")
        create_windows_icon(icon_path)
    
    # PyInstaller 실행
    print("📦 PyInstaller로 실행파일 빌드 중...")
    try:
        subprocess.run([
            sys.executable, "-m", "PyInstaller",
            "--clean",
            "--noconfirm",
            "AI_Tistory_Windows.spec"
        ], check=True)
        
        print("✅ 실행파일 빌드 성공!")
        
        # 설치 프로그램 생성
        create_installer()
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 빌드 실패: {e}")
        return False
    
    print("\n" + "=" * 50)
    print("✅ Windows 빌드 완료!")
    print(f"📁 실행파일 위치: dist/AI_Tistory.exe")
    
    return True

def create_version_info():
    """Windows 버전 정보 파일 생성"""
    version_info = """
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=(1, 0, 0, 0),
    prodvers=(1, 0, 0, 0),
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo(
      [
      StringTable(
        u'040904B0',
        [StringStruct(u'CompanyName', u'AI Tistory'),
        StringStruct(u'FileDescription', u'AI 기반 티스토리 자동 포스팅 시스템'),
        StringStruct(u'FileVersion', u'1.0.0.0'),
        StringStruct(u'InternalName', u'AI_Tistory'),
        StringStruct(u'LegalCopyright', u'Copyright © 2024 AI Tistory'),
        StringStruct(u'OriginalFilename', u'AI_Tistory.exe'),
        StringStruct(u'ProductName', u'AI Tistory'),
        StringStruct(u'ProductVersion', u'1.0.0.0')])
      ]), 
    VarFileInfo([VarStruct(u'Translation', [1033, 1200])])
  ]
)
"""
    with open('version_info.txt', 'w', encoding='utf-8') as f:
        f.write(version_info)
    print("📄 버전 정보 파일 생성 완료")

def create_windows_icon(icon_path):
    """Windows ICO 아이콘 생성"""
    try:
        from PIL import Image, ImageDraw, ImageFont
        
        # 여러 크기의 아이콘 생성
        sizes = [16, 32, 48, 64, 128, 256]
        images = []
        
        for size in sizes:
            img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            
            # 그라데이션 배경
            for i in range(size):
                color = (102, 126, 234, 255)
                draw.rectangle([(0, i), (size, i+1)], fill=color)
            
            # AI 텍스트
            font_size = size // 3
            try:
                font = ImageFont.truetype("arial.ttf", font_size)
            except:
                font = ImageFont.load_default()
            
            text = "AI"
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            x = (size - text_width) // 2
            y = (size - text_height) // 2
            
            draw.text((x, y), text, fill=(255, 255, 255, 255), font=font)
            
            images.append(img)
        
        # ICO 파일로 저장
        images[0].save(icon_path, format='ICO', sizes=[(s, s) for s in sizes])
        print("✅ Windows 아이콘 생성 완료")
        
    except Exception as e:
        print(f"⚠️ 아이콘 생성 실패: {e}")
        # 빈 ico 파일 생성
        icon_path.touch()

def create_installer():
    """Inno Setup 설치 스크립트 생성"""
    
    installer_script = """
[Setup]
AppId={{AI-TISTORY-APP-001}}
AppName=AI Tistory
AppVersion=1.0.0
AppPublisher=AI Tistory
AppPublisherURL=https://github.com/stresspoon/auto_tistory
AppSupportURL=https://github.com/stresspoon/auto_tistory/issues
AppUpdatesURL=https://github.com/stresspoon/auto_tistory/releases
DefaultDirName={autopf}\\AI Tistory
DefaultGroupName=AI Tistory
AllowNoIcons=yes
LicenseFile=LICENSE.txt
OutputDir=dist
OutputBaseFilename=AI_Tistory_Setup
SetupIconFile=assets\\icon.ico
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin

[Languages]
Name: "korean"; MessagesFile: "compiler:Languages\\Korean.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "quicklaunchicon"; Description: "{cm:CreateQuickLaunchIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked; OnlyBelowVersion: 6.1; Check: not IsAdminInstallMode

[Files]
Source: "dist\\AI_Tistory.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "content_templates\\*"; DestDir: "{app}\\content_templates"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\\AI Tistory"; Filename: "{app}\\AI_Tistory.exe"
Name: "{group}\\{cm:UninstallProgram,AI Tistory}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\\AI Tistory"; Filename: "{app}\\AI_Tistory.exe"; Tasks: desktopicon
Name: "{userappdata}\\Microsoft\\Internet Explorer\\Quick Launch\\AI Tistory"; Filename: "{app}\\AI_Tistory.exe"; Tasks: quicklaunchicon

[Run]
Filename: "{app}\\AI_Tistory.exe"; Description: "{cm:LaunchProgram,AI Tistory}"; Flags: nowait postinstall skipifsilent

[Registry]
Root: HKLM; Subkey: "Software\\AI Tistory"; ValueType: string; ValueName: "InstallPath"; ValueData: "{app}"
Root: HKLM; Subkey: "Software\\AI Tistory"; ValueType: string; ValueName: "Version"; ValueData: "1.0.0"
"""
    
    # LICENSE 파일이 없으면 생성
    if not Path("LICENSE.txt").exists():
        with open("LICENSE.txt", "w", encoding='utf-8') as f:
            f.write("MIT License\n\nCopyright (c) 2024 AI Tistory\n\n")
    
    with open("installer.iss", "w", encoding='utf-8') as f:
        f.write(installer_script)
    
    print("📦 Inno Setup 설치 스크립트 생성 완료")
    print("   Inno Setup으로 installer.iss를 컴파일하여 설치 프로그램을 만들 수 있습니다.")

if __name__ == "__main__":
    # 필요한 패키지 설치 확인
    required = ["pyinstaller", "pillow"]
    
    for package in required:
        try:
            __import__(package)
        except ImportError:
            print(f"📦 {package} 설치 중...")
            subprocess.run([sys.executable, "-m", "pip", "install", package])
    
    build_windows_exe()