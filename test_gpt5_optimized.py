#!/usr/bin/env python3
"""
GPT-5-mini API 최적화 테스트 스크립트
Chat Completions API와 Responses API를 모두 시도합니다.
"""

import asyncio
import os
from pathlib import Path
from dotenv import load_dotenv
from ai_content_generator import AIContentGenerator
import json

# .env 파일 로드
load_dotenv()

async def test_gpt5_mini_apis():
    """GPT-5-mini의 다양한 API 접근 방법 테스트"""
    
    print("🚀 GPT-5-mini API 최적화 테스트 시작...")
    print("=" * 50)
    
    # API 키 확인
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ API 키가 설정되지 않았습니다.")
        return
    
    print(f"✅ API 키 로드됨: {api_key[:20]}...")
    
    # AI 생성기 초기화
    generator = AIContentGenerator(api_key=api_key)
    
    # 테스트 시나리오들
    test_cases = [
        {
            "keyword": "파이썬 비동기 프로그래밍",
            "template": "tech_blog",
            "priority": "quality",  # 품질 우선
            "description": "기술 블로그 (품질 우선)"
        },
        {
            "keyword": "주말 브런치 카페 추천",
            "template": "lifestyle",
            "priority": "speed",  # 속도 우선
            "description": "라이프스타일 (속도 우선)"
        },
        {
            "keyword": "맥북 에어 M3 리뷰",
            "template": "review",
            "priority": "cost",  # 비용 우선
            "description": "리뷰 (비용 최적화)"
        }
    ]
    
    results = []
    
    for i, test_case in enumerate(test_cases[:1], 1):  # 일단 첫 번째만 테스트
        print(f"\n📝 테스트 {i}: {test_case['description']}")
        print(f"   키워드: '{test_case['keyword']}'")
        print("-" * 40)
        
        try:
            # 모델 설정 선택
            speed_priority = test_case['priority'] == 'speed'
            cost_priority = test_case['priority'] == 'cost'
            
            settings = generator.choose_model_settings(
                test_case['template'],
                speed_priority=speed_priority,
                cost_priority=cost_priority
            )
            
            print(f"⚙️ 선택된 설정:")
            print(f"   - Reasoning effort: {settings.get('reasoning_effort', 'default')}")
            print(f"   - Verbosity: {settings.get('verbosity', 'default')}")
            print(f"   - Temperature: {settings.get('temperature', 0.7)}")
            
            # 컨텐츠 생성 (재시도 로직 포함)
            print("⏳ 컨텐츠 생성 중...")
            
            content = await generator.generate_content_with_retry(
                keyword=test_case['keyword'],
                template_type=test_case['template'],
                target_length=800,
                max_retries=3
            )
            
            if content:
                print("✅ 컨텐츠 생성 성공!")
                print(f"📌 제목: {content['title']}")
                print(f"🏷️ 태그: {', '.join(content['tags'])}")
                print(f"📁 카테고리: {content['category']}")
                print(f"🤖 사용된 모델: {content.get('model', 'unknown')}")
                
                # 통계 수집
                results.append({
                    "test_case": test_case['description'],
                    "success": True,
                    "model": content.get('model'),
                    "title_length": len(content['title']),
                    "content_length": len(content['content']),
                    "tags_count": len(content['tags'])
                })
                
                # HTML 파일 저장
                output_dir = Path("generated_content")
                output_dir.mkdir(exist_ok=True)
                
                filename = f"{test_case['keyword'].replace(' ', '_')}_{test_case['priority']}.html"
                output_file = output_dir / filename
                
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(f"""
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <title>{content['title']}</title>
    <style>
        body {{ 
            font-family: 'Noto Sans KR', sans-serif; 
            max-width: 900px; 
            margin: 0 auto; 
            padding: 20px;
            line-height: 1.8;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
        }}
        .meta {{
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 30px;
            border-left: 4px solid #667eea;
        }}
        .content {{
            font-size: 16px;
            color: #333;
        }}
        .content h2 {{
            color: #667eea;
            margin-top: 30px;
        }}
        .content h3 {{
            color: #764ba2;
            margin-top: 25px;
        }}
        pre {{
            background: #f4f4f4;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
        }}
        .image-placeholder {{
            background: linear-gradient(135deg, #e0e0e0 0%, #f5f5f5 100%);
            padding: 40px;
            text-align: center;
            margin: 20px 0;
            border-radius: 8px;
            border: 2px dashed #ccc;
            color: #666;
        }}
        .tags {{
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-top: 10px;
        }}
        .tag {{
            background: #667eea;
            color: white;
            padding: 5px 12px;
            border-radius: 20px;
            font-size: 14px;
        }}
        .test-info {{
            background: #fff3cd;
            border: 1px solid #ffc107;
            border-radius: 5px;
            padding: 15px;
            margin-bottom: 20px;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>{content['title']}</h1>
    </div>
    
    <div class="test-info">
        <strong>🧪 테스트 정보</strong><br>
        우선순위: {test_case['priority'].upper()}<br>
        템플릿: {test_case['template']}<br>
        모델: {content.get('model', 'unknown')}
    </div>
    
    <div class="meta">
        <p><strong>📝 키워드:</strong> {test_case['keyword']}</p>
        <p><strong>📁 카테고리:</strong> {content['category']}</p>
        <p><strong>💬 요약:</strong> {content['summary']}</p>
        <div class="tags">
            <strong>🏷️ 태그:</strong>
            {''.join([f'<span class="tag">{tag}</span>' for tag in content['tags']])}
        </div>
        <p><strong>⏰ 생성 시간:</strong> {content['generated_at']}</p>
    </div>
    
    <div class="content">
        {content['content']}
    </div>
</body>
</html>
""")
                print(f"💾 HTML 파일 저장됨: {output_file}")
                
            else:
                print("❌ 컨텐츠 생성 실패")
                results.append({
                    "test_case": test_case['description'],
                    "success": False,
                    "model": None
                })
                
        except Exception as e:
            print(f"❌ 오류 발생: {e}")
            results.append({
                "test_case": test_case['description'],
                "success": False,
                "error": str(e)
            })
    
    # 테스트 결과 요약
    print("\n" + "=" * 50)
    print("📊 테스트 결과 요약")
    print("=" * 50)
    
    for result in results:
        status = "✅" if result.get('success') else "❌"
        print(f"{status} {result['test_case']}")
        if result.get('success'):
            print(f"   - 모델: {result['model']}")
            print(f"   - 제목 길이: {result['title_length']}자")
            print(f"   - 본문 길이: {result['content_length']}자")
            print(f"   - 태그 수: {result['tags_count']}개")
        else:
            if 'error' in result:
                print(f"   - 오류: {result['error']}")
    
    # 결과를 JSON으로 저장
    results_file = Path("generated_content") / "test_results.json"
    with open(results_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\n📄 테스트 결과 저장됨: {results_file}")
    
    print("\n✅ 모든 테스트 완료!")

if __name__ == "__main__":
    asyncio.run(test_gpt5_mini_apis())