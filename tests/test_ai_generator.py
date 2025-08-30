"""
AI Content Generator 단위 테스트
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from pathlib import Path
import json
import sys
import os

# 상위 디렉토리를 경로에 추가
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_content_generator import AIContentGenerator


class TestAIContentGenerator:
    """AI 컨텐츠 생성기 테스트"""
    
    @pytest.fixture
    def generator(self, tmp_path):
        """테스트용 생성기 인스턴스"""
        with patch.dict(os.environ, {'OPENAI_API_KEY': 'test-key'}):
            gen = AIContentGenerator()
            gen.templates_path = tmp_path / "templates"
            gen.templates_path.mkdir(exist_ok=True)
            return gen
    
    def test_initialization(self):
        """초기화 테스트"""
        with patch.dict(os.environ, {'OPENAI_API_KEY': 'test-key'}):
            generator = AIContentGenerator()
            assert generator.api_key == 'test-key'
            assert generator.templates_path.exists()
    
    def test_initialization_without_api_key(self):
        """API 키 없이 초기화"""
        with patch.dict(os.environ, {}, clear=True):
            generator = AIContentGenerator()
            assert generator.api_key is None
    
    def test_load_default_templates(self, generator):
        """기본 템플릿 로드 테스트"""
        assert 'tech_blog' in generator.templates
        assert 'lifestyle' in generator.templates
        assert 'review' in generator.templates
        assert 'tutorial' in generator.templates
        
        # 템플릿 구조 확인
        tech_template = generator.templates['tech_blog']
        assert 'system_prompt' in tech_template
        assert 'structure' in tech_template
        assert 'min_words' in tech_template
    
    def test_save_and_load_templates(self, generator):
        """템플릿 저장 및 로드 테스트"""
        # 템플릿 수정
        generator.templates['custom'] = {
            'system_prompt': 'Custom prompt',
            'structure': ['intro', 'body'],
            'min_words': 500
        }
        
        # 저장
        generator.save_templates()
        
        # 새 인스턴스로 로드
        new_gen = AIContentGenerator()
        new_gen.templates_path = generator.templates_path
        new_gen.load_templates()
        
        assert 'custom' in new_gen.templates
        assert new_gen.templates['custom']['system_prompt'] == 'Custom prompt'
    
    def test_build_prompt(self, generator):
        """프롬프트 생성 테스트"""
        template = generator.templates['tech_blog']
        prompt = generator._build_prompt(
            'Python 웹 스크래핑',
            template,
            '초보자 대상',
            1000
        )
        
        assert 'Python 웹 스크래핑' in prompt
        assert '1000' in prompt
        assert '초보자 대상' in prompt
        assert 'SEO' in prompt
    
    def test_format_code_blocks(self, generator):
        """코드 블록 포맷팅 테스트"""
        content = """
        텍스트
        ```python
        def hello():
            print("Hello")
        ```
        더 많은 텍스트
        """
        
        formatted = generator._format_code_blocks(content)
        assert '<pre><code class="language-python">' in formatted
        assert '</code></pre>' in formatted
    
    def test_format_image_placeholders(self, generator):
        """이미지 플레이스홀더 포맷팅 테스트"""
        content = "텍스트 [이미지: 스크린샷] 더 많은 텍스트"
        formatted = generator._format_image_placeholders(content)
        
        assert 'class="image-placeholder"' in formatted
        assert 'data-description="스크린샷"' in formatted
    
    def test_process_content(self, generator):
        """컨텐츠 처리 테스트"""
        raw_content = """---제목---
테스트 제목

---태그---
태그1, 태그2, 태그3

---카테고리---
기술

---요약---
테스트 요약

---본문---
<h1>본문</h1>
```python
code
```
[이미지: 테스트]
"""
        
        processed = generator._process_content(raw_content, generator.templates['tech_blog'])
        
        assert processed['제목'] == '테스트 제목'
        assert processed['태그'] == '태그1, 태그2, 태그3'
        assert processed['카테고리'] == '기술'
        assert processed['요약'] == '테스트 요약'
        assert '<pre><code' in processed['content']
        assert 'image-placeholder' in processed['content']
    
    def test_generate_metadata(self, generator):
        """메타데이터 생성 테스트"""
        processed_content = {
            '제목': '테스트 포스트',
            '태그': 'python, 웹, 스크래핑',
            '카테고리': '기술',
            '요약': '테스트 요약입니다'
        }
        
        metadata = generator._generate_metadata('test keyword', processed_content)
        
        assert metadata['title'] == '테스트 포스트'
        assert len(metadata['tags']) == 3
        assert metadata['tags'][0] == 'python'
        assert metadata['category'] == '기술'
        assert metadata['summary'] == '테스트 요약입니다'
    
    @pytest.mark.asyncio
    async def test_generate_content_without_api_key(self, generator):
        """API 키 없이 컨텐츠 생성 시도"""
        generator.api_key = None
        
        with pytest.raises(ValueError, match="OpenAI API 키가 설정되지 않았습니다"):
            await generator.generate_content('test keyword')
    
    @pytest.mark.asyncio
    @patch('openai.OpenAI')
    async def test_generate_content_success(self, mock_openai_class, generator):
        """컨텐츠 생성 성공 테스트 (GPT-5 폴백 포함)"""
        # Mock OpenAI client
        mock_client = Mock()
        mock_openai_class.return_value = mock_client
        
        # GPT-5 실패하고 GPT-4로 폴백하는 시나리오
        mock_client.responses.create.side_effect = Exception("GPT-5 not available")
        
        # GPT-4 폴백을 위한 httpx mock
        with patch('httpx.AsyncClient.post') as mock_post:
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "choices": [{
                    "message": {
                        "content": """---제목---
AI로 작성된 포스트

---태그---
AI, 자동화, 블로그

---카테고리---
기술

---요약---
AI가 작성한 테스트 포스트

---본문---
<h1>테스트</h1>
<p>내용</p>
"""
                    }
                }]
            }
            mock_response.raise_for_status = Mock()
            mock_post.return_value = mock_response
            
            # 새로운 generator 인스턴스 생성 (mocked client와 함께)
            generator.client = mock_client
            
            result = await generator.generate_content('test keyword')
            
            assert result is not None
            assert result['title'] == 'AI로 작성된 포스트'
            assert result['keyword'] == 'test keyword'
            assert len(result['tags']) == 3
            assert result['template_type'] == 'tech_blog'
            assert 'gpt-4' in result['model'].lower()
    
    @pytest.mark.asyncio
    @patch('httpx.AsyncClient.post')
    async def test_generate_content_api_error(self, mock_post, generator):
        """API 오류 처리 테스트"""
        mock_post.side_effect = Exception("API Error")
        
        result = await generator.generate_content('test keyword')
        
        assert result is None
    
    def test_generate_content_sync(self, generator):
        """동기 버전 컨텐츠 생성 테스트"""
        async def async_return():
            return {'test': 'data'}
        
        with patch.object(generator, 'generate_content') as mock_async:
            mock_async.return_value = async_return()
            
            result = generator.generate_content_sync('test keyword')
            
            mock_async.assert_called_once_with('test keyword')


if __name__ == '__main__':
    pytest.main([__file__, '-v'])