"""
AI 컨텐츠 생성 모듈
OpenAI API를 사용하여 키워드 기반 블로그 포스트 자동 생성
"""

import os
import json
from typing import Dict, List, Optional
from datetime import datetime
from openai import OpenAI
from pathlib import Path

class AIContentGenerator:
    """AI 기반 컨텐츠 생성기"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        초기화
        
        Args:
            api_key: OpenAI API 키 (없으면 환경변수에서 읽기)
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        
        # OpenAI 클라이언트 초기화
        if self.api_key:
            self.client = OpenAI(api_key=self.api_key)
        else:
            self.client = None
        
        # 템플릿 설정 로드
        self.templates_path = Path("content_templates")
        self.templates_path.mkdir(exist_ok=True)
        self.load_templates()
        
    def load_templates(self):
        """컨텐츠 템플릿 로드"""
        template_file = self.templates_path / "templates.json"
        
        if template_file.exists():
            with open(template_file, 'r', encoding='utf-8') as f:
                self.templates = json.load(f)
        else:
            # 기본 템플릿
            self.templates = {
                "tech_blog": {
                    "system_prompt": """당신은 전문 테크 블로거입니다. 
                    SEO에 최적화되고 읽기 쉬운 기술 블로그 포스트를 작성합니다.
                    한국어로 작성하며, 친근하면서도 전문적인 톤을 유지합니다.""",
                    "structure": [
                        "흥미로운 도입부",
                        "핵심 개념 설명",
                        "실제 예제나 사례",
                        "실용적인 팁",
                        "결론 및 요약"
                    ],
                    "min_words": 800,
                    "include_code": True,
                    "include_images_placeholder": True
                },
                "lifestyle": {
                    "system_prompt": """당신은 라이프스타일 블로거입니다.
                    일상적이고 공감가는 내용을 친근한 어투로 작성합니다.
                    독자와 대화하는 듯한 톤을 유지합니다.""",
                    "structure": [
                        "개인적인 경험이나 관찰",
                        "주제에 대한 설명",
                        "실용적인 조언",
                        "독자 참여 유도"
                    ],
                    "min_words": 600,
                    "include_code": False,
                    "include_images_placeholder": True
                },
                "review": {
                    "system_prompt": """당신은 제품/서비스 리뷰 전문가입니다.
                    객관적이면서도 개인적인 경험을 균형있게 전달합니다.
                    장단점을 명확히 제시합니다.""",
                    "structure": [
                        "제품/서비스 소개",
                        "사용 경험",
                        "장점 분석",
                        "단점 분석",
                        "추천 대상",
                        "총평 및 평점"
                    ],
                    "min_words": 700,
                    "include_code": False,
                    "include_images_placeholder": True
                },
                "tutorial": {
                    "system_prompt": """당신은 친절한 교육자입니다.
                    복잡한 내용을 단계별로 쉽게 설명합니다.
                    초보자도 따라할 수 있도록 상세히 작성합니다.""",
                    "structure": [
                        "학습 목표",
                        "필요한 사전 지식",
                        "단계별 설명",
                        "주의사항",
                        "추가 학습 자료"
                    ],
                    "min_words": 1000,
                    "include_code": True,
                    "include_images_placeholder": True
                }
            }
            self.save_templates()
    
    def save_templates(self):
        """템플릿 저장"""
        template_file = self.templates_path / "templates.json"
        with open(template_file, 'w', encoding='utf-8') as f:
            json.dump(self.templates, f, ensure_ascii=False, indent=2)
    
    async def generate_content(self, 
                              keyword: str,
                              template_type: str = "tech_blog",
                              additional_instructions: str = "",
                              target_length: int = 1000) -> Dict:
        """
        키워드 기반 컨텐츠 생성 (GPT-5-mini 우선, 폴백 지원)
        
        Args:
            keyword: 주제 키워드
            template_type: 템플릿 유형
            additional_instructions: 추가 지침
            target_length: 목표 단어 수
            
        Returns:
            생성된 컨텐츠 딕셔너리
        """
        if not self.client:
            raise ValueError("OpenAI API 키가 설정되지 않았습니다")
        
        template = self.templates.get(template_type, self.templates["tech_blog"])
        
        # 먼저 GPT-5-mini Chat Completions API 시도
        try:
            print("🚀 GPT-5-mini로 컨텐츠 생성 시도 중...")
            
            # GPT-5-mini Chat Completions API 사용
            response = self.client.chat.completions.create(
                model="gpt-5-mini",  # 또는 "gpt-5-mini-2025-08-07"
                messages=[
                    {"role": "system", "content": template["system_prompt"]},
                    {"role": "user", "content": self._build_prompt(keyword, template, additional_instructions, target_length)}
                ],
                temperature=0.7,
                max_tokens=min(target_length * 10, 128000)  # GPT-5-mini는 최대 128K 출력 지원
            )
            
            content = response.choices[0].message.content
            
            # 컨텐츠 후처리
            processed_content = self._process_content(content, template)
            
            # 메타데이터 생성
            metadata = self._generate_metadata(keyword, processed_content)
            
            print("✅ GPT-5-mini로 컨텐츠 생성 성공!")
            
            return {
                "title": metadata["title"],
                "content": processed_content["content"],
                "tags": metadata["tags"],
                "category": metadata["category"],
                "summary": metadata["summary"],
                "generated_at": datetime.now().isoformat(),
                "keyword": keyword,
                "template_type": template_type,
                "model": "gpt-5-mini"
            }
            
        except Exception as e:
            print(f"⚠️ GPT-5-mini API 실패: {e}")
            
            # Responses API로 재시도
            try:
                print("🔄 GPT-5-mini Responses API로 재시도 중...")
                
                # 시스템 프롬프트와 사용자 프롬프트 결합
                full_prompt = f"""{template["system_prompt"]}

{self._build_prompt(keyword, template, additional_instructions, target_length)}"""
                
                # Responses API 사용
                result = self.client.responses.create(
                    model="gpt-5-mini",
                    input=full_prompt,
                    reasoning={
                        "effort": "medium" if template_type in ["tech_blog", "tutorial"] else "minimal"
                    },
                    text={
                        "verbosity": "high" if template_type in ["tutorial", "review"] else "medium"
                    }
                )
                
                content = result.output_text
                processed_content = self._process_content(content, template)
                metadata = self._generate_metadata(keyword, processed_content)
                
                print("✅ GPT-5-mini Responses API로 컨텐츠 생성 성공!")
                
                return {
                    "title": metadata["title"],
                    "content": processed_content["content"],
                    "tags": metadata["tags"],
                    "category": metadata["category"],
                    "summary": metadata["summary"],
                    "generated_at": datetime.now().isoformat(),
                    "keyword": keyword,
                    "template_type": template_type,
                    "model": "gpt-5-mini (responses)"
                }
                
            except Exception as responses_error:
                print(f"⚠️ GPT-5-mini Responses API도 실패: {responses_error}")
                
                # 최종 폴백: GPT-4로 재시도
                try:
                    print("🔄 GPT-4o-mini로 최종 폴백 중...")
                    return await self._fallback_to_gpt4(keyword, template, additional_instructions, target_length, template_type)
                except Exception as fallback_error:
                    print(f"❌ 모든 API 시도 실패: {fallback_error}")
                    return None
    
    async def _fallback_to_gpt4(self, keyword: str, template: Dict, 
                                additional_instructions: str, target_length: int,
                                template_type: str) -> Dict:
        """GPT-4 폴백 메서드"""
        import httpx
        
        prompt = self._build_prompt(keyword, template, additional_instructions, target_length)
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "gpt-4o-mini",
            "messages": [
                {"role": "system", "content": template["system_prompt"]},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 4000
        }
        
        api_url = "https://api.openai.com/v1/chat/completions"
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(api_url, headers=headers, json=payload)
            response.raise_for_status()
            result = response.json()
            content = result["choices"][0]["message"]["content"]
        
        processed_content = self._process_content(content, template)
        metadata = self._generate_metadata(keyword, processed_content)
        
        return {
            "title": metadata["title"],
            "content": processed_content["content"],
            "tags": metadata["tags"],
            "category": metadata["category"],
            "summary": metadata["summary"],
            "generated_at": datetime.now().isoformat(),
            "keyword": keyword,
            "template_type": template_type,
            "model": "gpt-4o-mini (fallback)"
        }
    
    def _build_prompt(self, keyword: str, template: Dict, 
                     additional_instructions: str, target_length: int) -> str:
        """프롬프트 구성"""
        structure_text = "\n".join([f"- {item}" for item in template["structure"]])
        
        prompt = f"""
주제: {keyword}

다음 구조로 블로그 포스트를 작성해주세요:
{structure_text}

요구사항:
1. 약 {target_length}단어 분량으로 작성
2. SEO에 최적화된 제목 제안
3. 관련 태그 5-7개 제안
4. HTML 형식으로 작성 (h2, h3, p, ul, li 등 사용)
5. 자연스럽고 읽기 쉬운 문체
6. 실용적이고 가치있는 정보 포함
"""
        
        if template.get("include_code"):
            prompt += "\n7. 관련 코드 예제 포함 (```language 형식)"
        
        if template.get("include_images_placeholder"):
            prompt += "\n8. 이미지가 들어갈 위치에 [이미지: 설명] 표시"
        
        if additional_instructions:
            prompt += f"\n\n추가 지침: {additional_instructions}"
        
        prompt += """

출력 형식:
---제목---
[제목 작성]

---태그---
[태그1, 태그2, ...]

---카테고리---
[카테고리명]

---요약---
[2-3문장 요약]

---본문---
[HTML 형식의 본문]
"""
        
        return prompt
    
    def _process_content(self, raw_content: str, template: Dict) -> Dict:
        """생성된 컨텐츠 후처리"""
        sections = {}
        current_section = None
        content_lines = []
        
        for line in raw_content.split('\n'):
            if line.startswith('---') and line.endswith('---'):
                if current_section and content_lines:
                    sections[current_section] = '\n'.join(content_lines).strip()
                    content_lines = []
                current_section = line.replace('---', '').strip().lower()
            else:
                content_lines.append(line)
        
        if current_section and content_lines:
            sections[current_section] = '\n'.join(content_lines).strip()
        
        # 본문 HTML 정리
        if '본문' in sections:
            content = sections['본문']
            # 코드 블록 처리
            content = self._format_code_blocks(content)
            # 이미지 플레이스홀더 처리
            content = self._format_image_placeholders(content)
            sections['content'] = content
        
        return sections
    
    def _format_code_blocks(self, content: str) -> str:
        """코드 블록 포맷팅"""
        import re
        
        # ```language 형식을 <pre><code> 형식으로 변환
        pattern = r'```(\w+)?\n(.*?)```'
        
        def replace_code(match):
            lang = match.group(1) or ''
            code = match.group(2)
            return f'<pre><code class="language-{lang}">{code}</code></pre>'
        
        return re.sub(pattern, replace_code, content, flags=re.DOTALL)
    
    def _format_image_placeholders(self, content: str) -> str:
        """이미지 플레이스홀더 포맷팅"""
        import re
        
        # [이미지: 설명] 형식을 HTML로 변환
        pattern = r'\[이미지:\s*(.*?)\]'
        
        def replace_image(match):
            description = match.group(1)
            return f'<div class="image-placeholder" data-description="{description}">[이미지 위치: {description}]</div>'
        
        return re.sub(pattern, replace_image, content)
    
    def _generate_metadata(self, keyword: str, processed_content: Dict) -> Dict:
        """메타데이터 생성"""
        metadata = {
            "title": processed_content.get('제목', f"{keyword}에 대한 포스트"),
            "tags": [],
            "category": processed_content.get('카테고리', '일반'),
            "summary": processed_content.get('요약', '')
        }
        
        # 태그 파싱
        if '태그' in processed_content:
            tags_text = processed_content['태그']
            tags = [tag.strip() for tag in tags_text.split(',')]
            metadata['tags'] = tags[:7]  # 최대 7개
        
        return metadata
    
    def choose_model_settings(self, template_type: str, speed_priority: bool = False, cost_priority: bool = False) -> Dict:
        """
        템플릿 타입과 우선순위에 따른 최적 모델 설정 선택
        
        Args:
            template_type: 템플릿 유형
            speed_priority: 속도 우선
            cost_priority: 비용 우선
            
        Returns:
            모델 설정 딕셔너리
        """
        if cost_priority:
            # 비용 최적화: 최소한의 추론과 간결한 출력
            return {
                "reasoning_effort": "minimal",
                "verbosity": "low",
                "temperature": 0.5
            }
        elif speed_priority:
            # 속도 최적화: 빠른 추론과 중간 출력
            return {
                "reasoning_effort": "minimal",
                "verbosity": "medium",
                "temperature": 0.6
            }
        else:
            # 템플릿별 최적 설정
            settings_map = {
                "tech_blog": {
                    "reasoning_effort": "medium",
                    "verbosity": "high",
                    "temperature": 0.7
                },
                "tutorial": {
                    "reasoning_effort": "medium",
                    "verbosity": "high",
                    "temperature": 0.6
                },
                "review": {
                    "reasoning_effort": "minimal",
                    "verbosity": "medium",
                    "temperature": 0.7
                },
                "lifestyle": {
                    "reasoning_effort": "minimal",
                    "verbosity": "medium",
                    "temperature": 0.8
                }
            }
            return settings_map.get(template_type, settings_map["tech_blog"])
    
    async def generate_content_with_retry(self, keyword: str, max_retries: int = 3, **kwargs) -> Dict:
        """
        재시도 로직이 포함된 컨텐츠 생성
        
        Args:
            keyword: 주제 키워드
            max_retries: 최대 재시도 횟수
            **kwargs: generate_content에 전달할 추가 인자
            
        Returns:
            생성된 컨텐츠 딕셔너리
        """
        import time
        import openai
        
        for attempt in range(max_retries):
            try:
                return await self.generate_content(keyword, **kwargs)
                
            except openai.RateLimitError as e:
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt  # 지수 백오프
                    print(f"⏳ Rate limit 도달. {wait_time}초 대기 후 재시도...")
                    time.sleep(wait_time)
                    continue
                else:
                    print(f"❌ 최대 재시도 횟수 초과: {e}")
                    raise
                    
            except openai.APIError as e:
                print(f"❌ API 오류: {e}")
                if attempt < max_retries - 1:
                    print(f"🔄 재시도 {attempt + 1}/{max_retries}...")
                    continue
                else:
                    raise
                    
            except Exception as e:
                print(f"❌ 예기치 않은 오류: {e}")
                raise
        
        return None
    
    def generate_content_sync(self, keyword: str, **kwargs) -> Dict:
        """동기 버전 컨텐츠 생성"""
        import asyncio
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            return loop.run_until_complete(
                self.generate_content_with_retry(keyword, **kwargs)
            )
        finally:
            loop.close()

# 간단한 사용 예제
if __name__ == "__main__":
    generator = AIContentGenerator()
    
    # 테스트용 컨텐츠 생성
    content = generator.generate_content_sync(
        keyword="파이썬 웹 스크래핑",
        template_type="tutorial"
    )
    
    if content:
        print(f"제목: {content['title']}")
        print(f"태그: {', '.join(content['tags'])}")
        print(f"카테고리: {content['category']}")
        print(f"요약: {content['summary']}")
        print("\n--- 본문 미리보기 ---")
        print(content['content'][:500] + "...")