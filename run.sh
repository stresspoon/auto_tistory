#!/bin/bash

# 티스토리 자동 포스팅 시스템 실행 스크립트

echo "🚀 티스토리 자동 포스팅 시스템 시작"
echo "=================================="

# 옵션 선택
echo ""
echo "실행 모드를 선택하세요:"
echo "1) 로그인만"
echo "2) 웹 서버 (API)"
echo "3) 웹 UI (Streamlit)"
echo "4) 전체 시스템 (API + UI)"
echo "5) 단독 실행 (CLI)"
echo ""
read -p "선택 (1-5): " choice

case $choice in
    1)
        echo "🔐 로그인 프로세스 시작..."
        python tistory_login.py
        ;;
    2)
        echo "🌐 API 서버 시작..."
        python web_app.py
        ;;
    3)
        echo "🎨 Streamlit UI 시작..."
        streamlit run streamlit_ui.py
        ;;
    4)
        echo "🚀 전체 시스템 시작..."
        echo "API 서버를 백그라운드에서 실행합니다..."
        python web_app.py &
        API_PID=$!
        echo "API 서버 PID: $API_PID"
        
        sleep 3
        
        echo "Streamlit UI를 실행합니다..."
        streamlit run streamlit_ui.py
        
        # Streamlit 종료 시 API 서버도 종료
        kill $API_PID
        ;;
    5)
        echo "💻 CLI 모드 실행..."
        python tistory_auto_post.py
        ;;
    *)
        echo "❌ 잘못된 선택입니다"
        exit 1
        ;;
esac