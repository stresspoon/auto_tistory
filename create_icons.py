#!/usr/bin/env python3
"""
앱 아이콘 생성 스크립트
"""

from PIL import Image, ImageDraw, ImageFont
import os

def create_app_icon():
    """AI Tistory 앱 아이콘 생성"""
    
    # 1024x1024 기본 아이콘 생성 (macOS 권장 크기)
    size = 1024
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # 그라데이션 배경 (보라색 -> 파란색)
    for i in range(size):
        color = (
            int(138 - (138-56) * i/size),   # R: 138 -> 56
            int(43 + (101-43) * i/size),    # G: 43 -> 101
            int(226 - (226-196) * i/size),  # B: 226 -> 196
            255
        )
        draw.rectangle([0, i, size, i+1], fill=color)
    
    # 둥근 모서리 효과
    corner_radius = 180
    mask = Image.new('L', (size, size), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.rounded_rectangle([0, 0, size, size], corner_radius, fill=255)
    
    # 마스크 적용
    output = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    output.paste(img, (0, 0))
    output.putalpha(mask)
    
    # 중앙에 "AI" 텍스트 추가
    try:
        # 시스템 폰트 사용 시도
        from PIL import ImageFont
        font_size = 420
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
    except:
        # 기본 폰트 사용
        font = ImageFont.load_default()
    
    text = "AI"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    text_x = (size - text_width) // 2
    text_y = (size - text_height) // 2 - 50
    
    # 텍스트 그림자
    shadow_offset = 8
    draw.text((text_x + shadow_offset, text_y + shadow_offset), text, 
              fill=(0, 0, 0, 128), font=font)
    
    # 메인 텍스트
    draw.text((text_x, text_y), text, fill='white', font=font)
    
    # "Tistory" 서브텍스트
    try:
        sub_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 140)
    except:
        sub_font = font
    
    sub_text = "Tistory"
    bbox = draw.textbbox((0, 0), sub_text, font=sub_font)
    sub_width = bbox[2] - bbox[0]
    sub_x = (size - sub_width) // 2
    sub_y = text_y + text_height + 20
    
    draw.text((sub_x, sub_y), sub_text, fill='white', font=sub_font)
    
    return output

def create_ico_file(img, ico_path):
    """Windows ICO 파일 생성"""
    # ICO에 필요한 여러 크기 생성
    sizes = [16, 32, 48, 64, 128, 256]
    icons = []
    
    for size in sizes:
        resized = img.resize((size, size), Image.Resampling.LANCZOS)
        icons.append(resized)
    
    # ICO 파일로 저장
    icons[5].save(ico_path, format='ICO', sizes=[(s, s) for s in sizes])
    print(f"✅ Windows ICO 생성: {ico_path}")

def create_icns_file(img, icns_path):
    """macOS ICNS 파일 생성"""
    # 임시 PNG 저장
    temp_png = icns_path.replace('.icns', '_temp.png')
    img.save(temp_png, 'PNG')
    
    # sips 명령으로 ICNS 변환
    import subprocess
    try:
        # iconutil을 위한 iconset 생성
        iconset_path = icns_path.replace('.icns', '.iconset')
        os.makedirs(iconset_path, exist_ok=True)
        
        # 필요한 크기들 생성
        sizes = [
            (16, 1), (16, 2),
            (32, 1), (32, 2),
            (128, 1), (128, 2),
            (256, 1), (256, 2),
            (512, 1), (512, 2)
        ]
        
        for size, scale in sizes:
            actual_size = size * scale
            resized = img.resize((actual_size, actual_size), Image.Resampling.LANCZOS)
            
            if scale == 2:
                filename = f'icon_{size}x{size}@2x.png'
            else:
                filename = f'icon_{size}x{size}.png'
            
            resized.save(os.path.join(iconset_path, filename))
        
        # iconutil로 ICNS 생성
        subprocess.run(['iconutil', '-c', 'icns', iconset_path, '-o', icns_path], check=True)
        
        # 임시 파일 정리
        import shutil
        shutil.rmtree(iconset_path)
        os.remove(temp_png)
        
        print(f"✅ macOS ICNS 생성: {icns_path}")
        
    except subprocess.CalledProcessError as e:
        print(f"⚠️ ICNS 생성 실패, PNG 사용: {e}")
        # ICNS 생성 실패시 PNG를 그대로 사용
        img.save(icns_path.replace('.icns', '.png'), 'PNG')

def main():
    """메인 함수"""
    print("🎨 AI Tistory 앱 아이콘 생성 중...")
    
    # 아이콘 생성
    icon = create_app_icon()
    
    # assets 디렉토리 생성
    os.makedirs('assets', exist_ok=True)
    
    # PNG 저장 (원본)
    png_path = 'assets/icon.png'
    icon.save(png_path, 'PNG')
    print(f"✅ PNG 아이콘 생성: {png_path}")
    
    # Windows ICO 생성
    ico_path = 'assets/icon.ico'
    create_ico_file(icon, ico_path)
    
    # macOS ICNS 생성
    icns_path = 'assets/icon.icns'
    create_icns_file(icon, icns_path)
    
    print("\n✨ 모든 아이콘 생성 완료!")
    print("  - PNG: assets/icon.png")
    print("  - ICO: assets/icon.ico")
    print("  - ICNS: assets/icon.icns")

if __name__ == "__main__":
    main()