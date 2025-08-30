#!/bin/bash

# GitHub 저장소 설정 스크립트
# 이 스크립트는 프로젝트를 GitHub에 푸시합니다

echo "🚀 GitHub 저장소 설정 시작"
echo "================================"

# Git 초기화 확인
if [ ! -d ".git" ]; then
    echo "📦 Git 저장소 초기화 중..."
    git init
else
    echo "✅ Git 저장소가 이미 초기화되어 있습니다."
fi

# 사용자 정보 설정
echo ""
echo "👤 Git 사용자 정보 설정"
read -p "GitHub 사용자명: " username
read -p "GitHub 이메일: " email

git config user.name "$username"
git config user.email "$email"

# 원격 저장소 추가
echo ""
echo "🔗 원격 저장소 연결"
REPO_URL="https://github.com/stresspoon/auto_tistory.git"

# 기존 원격 저장소 확인
if git remote | grep -q "origin"; then
    echo "⚠️  기존 origin 원격 저장소를 제거합니다..."
    git remote remove origin
fi

git remote add origin $REPO_URL
echo "✅ 원격 저장소 추가 완료: $REPO_URL"

# 파일 추가 및 커밋
echo ""
echo "📝 파일 추가 및 커밋"
git add .
git commit -m "🎉 Initial commit: AI Tistory 자동 포스팅 시스템

- GPT-5-mini API 통합
- Playwright 기반 자동화
- CustomTkinter 모던 UI
- 크로스 플랫폼 빌드 지원
- GitHub Actions 워크플로우"

# 메인 브랜치 설정
git branch -M main

# GitHub에 푸시
echo ""
echo "📤 GitHub에 푸시 중..."
echo "⚠️  GitHub 인증이 필요할 수 있습니다."
echo "   Personal Access Token을 사용하세요."
echo ""

git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ GitHub 푸시 성공!"
    echo ""
    echo "📌 다음 단계:"
    echo "1. https://github.com/stresspoon/auto_tistory 에서 저장소 확인"
    echo "2. Settings → Actions → General에서 Actions 권한 활성화"
    echo "3. 태그 생성으로 자동 빌드 트리거:"
    echo "   git tag v1.0.0"
    echo "   git push --tags"
else
    echo ""
    echo "❌ 푸시 실패. 다음을 확인하세요:"
    echo "1. GitHub 저장소가 생성되어 있는지"
    echo "2. 접근 권한이 있는지"
    echo "3. Personal Access Token이 올바른지"
fi