#!/bin/bash

# 테스트 실행 스크립트

echo "🧪 AI 블로그 자동화 시스템 테스트"
echo "=================================="

# 색상 정의
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 테스트 타입 선택
echo ""
echo "테스트 타입을 선택하세요:"
echo "1) 전체 테스트 (unit + integration + e2e)"
echo "2) 단위 테스트만"
echo "3) 통합 테스트만"
echo "4) E2E 테스트만"
echo "5) 커버리지 리포트"
echo "6) 특정 파일 테스트"
echo ""
read -p "선택 (1-6): " choice

case $choice in
    1)
        echo -e "${GREEN}🚀 전체 테스트 실행${NC}"
        pytest tests/ -v --cov=. --cov-report=html --cov-report=term
        ;;
    2)
        echo -e "${GREEN}🔬 단위 테스트 실행${NC}"
        pytest tests/ -v -m unit
        ;;
    3)
        echo -e "${GREEN}🔗 통합 테스트 실행${NC}"
        pytest tests/ -v -m integration
        ;;
    4)
        echo -e "${GREEN}🌐 E2E 테스트 실행${NC}"
        # Playwright 브라우저 설치 확인
        playwright install chromium
        pytest tests/test_e2e_playwright.py -v --headed
        ;;
    5)
        echo -e "${GREEN}📊 커버리지 리포트 생성${NC}"
        pytest tests/ --cov=. --cov-report=html --cov-report=term-missing
        echo ""
        echo -e "${YELLOW}📁 HTML 리포트: htmlcov/index.html${NC}"
        
        # 리포트 자동 열기 (macOS)
        if [[ "$OSTYPE" == "darwin"* ]]; then
            open htmlcov/index.html
        fi
        ;;
    6)
        echo "테스트할 파일 경로 입력:"
        read -p "파일: " test_file
        echo -e "${GREEN}🎯 특정 파일 테스트: $test_file${NC}"
        pytest $test_file -v
        ;;
    *)
        echo -e "${RED}❌ 잘못된 선택${NC}"
        exit 1
        ;;
esac

# 테스트 결과 확인
if [ $? -eq 0 ]; then
    echo ""
    echo -e "${GREEN}✅ 테스트 성공!${NC}"
else
    echo ""
    echo -e "${RED}❌ 테스트 실패${NC}"
    exit 1
fi

# 테스트 요약
echo ""
echo "📋 테스트 요약:"
echo "---------------"
pytest tests/ --co -q | tail -5