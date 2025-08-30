#!/usr/bin/env python3
"""
GPT-5 API 실제 테스트 스크립트
실제 API 키로 컨텐츠 생성을 테스트합니다.
"""

import asyncio
import os
from pathlib import Path
from dotenv import load_dotenv
from ai_content_generator import AIContentGenerator

# .env 파일 로드
load_dotenv()

async def test_real_gpt5():
    """실제 GPT-5 API 테스트"""
    
    print("🚀 GPT-5 API 실제 테스트 시작...")
    print("=" * 50)
    
    # API 키 확인
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ API 키가 설정되지 않았습니다.")
        return
    
    print(f"✅ API 키 로드됨: {api_key[:20]}...")
    
    # AI 생성기 초기화
    generator = AIContentGenerator(api_key=api_key)
    
    # 테스트 키워드들
    test_keywords = [
        ("파이썬 웹 스크래핑 입문", "tutorial"),
        ("2024년 AI 트렌드", "tech_blog"),
        ("맥북 프로 M3 리뷰", "review"),
    ]
    
    for keyword, template in test_keywords[:1]:  # 일단 하나만 테스트
        print(f"\n📝 키워드: '{keyword}' (템플릿: {template})")
        print("-" * 40)
        
        try:
            # 컨텐츠 생성
            print("⏳ 컨텐츠 생성 중...")
            content = await generator.generate_content(
                keyword=keyword,
                template_type=template,
                target_length=800
            )
            
            if content:
                print("✅ 컨텐츠 생성 성공!")
                print(f"📌 제목: {content['title']}")
                print(f"🏷️ 태그: {', '.join(content['tags'])}")
                print(f"📁 카테고리: {content['category']}")
                print(f"📄 요약: {content['summary']}")
                print(f"🤖 모델: {content.get('model', 'unknown')}")
                print(f"\n📖 본문 미리보기 (처음 300자):")
                print("-" * 40)
                print(content['content'][:300] + "...")
                
                # 결과 저장
                output_dir = Path("generated_content")
                output_dir.mkdir(exist_ok=True)
                
                output_file = output_dir / f"{keyword.replace(' ', '_')}.html"
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(f"""
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <title>{content['title']}</title>
    <style>
        body {{ font-family: 'Noto Sans KR', sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }}
        .meta {{ background: #f5f5f5; padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
        .content {{ line-height: 1.8; }}
        .image-placeholder {{ background: #e0e0e0; padding: 20px; text-align: center; margin: 20px 0; }}
        pre {{ background: #f4f4f4; padding: 15px; overflow-x: auto; }}
    </style>
</head>
<body>
    <h1>{content['title']}</h1>
    <div class="meta">
        <p><strong>키워드:</strong> {keyword}</p>
        <p><strong>태그:</strong> {', '.join(content['tags'])}</p>
        <p><strong>카테고리:</strong> {content['category']}</p>
        <p><strong>요약:</strong> {content['summary']}</p>
        <p><strong>생성 시간:</strong> {content['generated_at']}</p>
    </div>
    <div class="content">
        {content['content']}
    </div>
</body>
</html>
""")
                print(f"\n💾 HTML 파일 저장됨: {output_file}")
                
            else:
                print("❌ 컨텐츠 생성 실패")
                
        except Exception as e:
            print(f"❌ 오류 발생: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "=" * 50)
    print("✅ 테스트 완료!")

if __name__ == "__main__":
    # 이벤트 루프 실행
    asyncio.run(test_real_gpt5())