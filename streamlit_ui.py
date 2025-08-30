"""
티스토리 자동 포스팅 Streamlit UI
사용자 친화적인 웹 인터페이스
"""

import streamlit as st
import requests
import json
from datetime import datetime, timedelta
import time

# API 설정
API_URL = "http://localhost:8000"

# 페이지 설정
st.set_page_config(
    page_title="티스토리 자동 포스팅",
    page_icon="✍️",
    layout="wide"
)

# 세션 상태 초기화
if 'task_ids' not in st.session_state:
    st.session_state.task_ids = []

# 타이틀
st.title("✍️ 티스토리 자동 포스팅 시스템")
st.markdown("---")

# 사이드바 - 로그인 상태
with st.sidebar:
    st.header("🔐 인증 상태")
    
    # 로그인 상태 확인
    try:
        response = requests.get(f"{API_URL}/auth/status")
        auth_data = response.json()
        
        if auth_data['logged_in']:
            st.success("✅ 로그인됨")
        else:
            st.error("❌ 로그인 필요")
            st.info("터미널에서 `python tistory_login.py`를 실행하여 로그인하세요")
    except:
        st.warning("⚠️ API 서버 연결 실패")
    
    st.markdown("---")
    
    # 작업 상태
    st.header("📊 작업 상태")
    if st.session_state.task_ids:
        for task_id in st.session_state.task_ids[-5:]:  # 최근 5개만 표시
            try:
                response = requests.get(f"{API_URL}/posts/status/{task_id}")
                task_data = response.json()
                
                if task_data['status'] == 'completed':
                    st.success(f"✅ {task_id[:8]}...")
                elif task_data['status'] == 'processing':
                    st.info(f"⏳ {task_id[:8]}...")
                elif task_data['status'] == 'failed':
                    st.error(f"❌ {task_id[:8]}...")
                else:
                    st.warning(f"⏸️ {task_id[:8]}...")
            except:
                pass

# 메인 컨텐츠
tab1, tab2, tab3, tab4 = st.tabs(["📝 단일 포스트", "📚 일괄 업로드", "📬 큐 관리", "⚙️ 설정"])

with tab1:
    st.header("단일 포스트 작성")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # 포스트 작성 폼
        title = st.text_input("제목", placeholder="포스트 제목을 입력하세요")
        
        # 에디터 타입 선택
        editor_type = st.radio("에디터 타입", ["텍스트", "HTML", "마크다운"], horizontal=True)
        
        if editor_type == "마크다운":
            content = st.text_area("내용 (마크다운)", height=400, placeholder="# 제목\n\n내용을 입력하세요...")
            # 마크다운 미리보기
            if content:
                st.markdown("### 미리보기")
                st.markdown(content)
        elif editor_type == "HTML":
            content = st.text_area("내용 (HTML)", height=400, 
                                  placeholder="<h1>제목</h1>\n<p>내용을 입력하세요...</p>")
        else:
            content = st.text_area("내용", height=400, placeholder="포스트 내용을 입력하세요...")
    
    with col2:
        # 포스트 옵션
        st.subheader("포스트 옵션")
        
        category = st.text_input("카테고리", placeholder="카테고리 이름")
        
        tags_input = st.text_input("태그", placeholder="태그1, 태그2, 태그3")
        tags = [tag.strip() for tag in tags_input.split(",")] if tags_input else []
        
        visibility = st.selectbox("공개 설정", ["public", "protected", "private"])
        
        # 예약 발행
        use_schedule = st.checkbox("예약 발행")
        schedule_time = None
        if use_schedule:
            schedule_date = st.date_input("발행 날짜")
            schedule_time_input = st.time_input("발행 시간")
            schedule_time = datetime.combine(schedule_date, schedule_time_input)
        
        # 발행 버튼
        if st.button("🚀 포스트 발행", type="primary", use_container_width=True):
            if title and content:
                # API 요청
                post_data = {
                    "title": title,
                    "content": content,
                    "category": category if category else None,
                    "tags": tags if tags else None,
                    "visibility": visibility,
                    "schedule_time": schedule_time.isoformat() if schedule_time else None
                }
                
                try:
                    response = requests.post(f"{API_URL}/posts/create", json=post_data)
                    if response.status_code == 200:
                        result = response.json()
                        st.success(f"✅ {result['message']}")
                        st.session_state.task_ids.append(result['task_id'])
                        
                        # 입력 필드 초기화
                        st.rerun()
                    else:
                        st.error(f"❌ 오류: {response.json()['detail']}")
                except Exception as e:
                    st.error(f"❌ API 오류: {str(e)}")
            else:
                st.warning("⚠️ 제목과 내용을 입력하세요")

with tab2:
    st.header("일괄 업로드")
    
    # CSV/JSON 파일 업로드
    uploaded_file = st.file_uploader("포스트 파일 업로드 (JSON)", type=['json'])
    
    if uploaded_file:
        posts_data = json.load(uploaded_file)
        
        # 포스트 미리보기
        st.subheader(f"📋 {len(posts_data)}개 포스트 미리보기")
        
        for i, post in enumerate(posts_data[:5], 1):  # 처음 5개만 미리보기
            with st.expander(f"포스트 {i}: {post.get('title', '제목 없음')}"):
                st.write(f"**내용:** {post.get('content', '')[:200]}...")
                if post.get('tags'):
                    st.write(f"**태그:** {', '.join(post['tags'])}")
                if post.get('category'):
                    st.write(f"**카테고리:** {post['category']}")
        
        if len(posts_data) > 5:
            st.info(f"... 그 외 {len(posts_data) - 5}개 포스트")
        
        # 업로드 버튼
        if st.button("📤 일괄 업로드 시작", type="primary"):
            try:
                response = requests.post(f"{API_URL}/posts/bulk", json=posts_data)
                if response.status_code == 200:
                    result = response.json()
                    st.success(f"✅ {result['message']}")
                    st.session_state.task_ids.append(result['task_id'])
                else:
                    st.error(f"❌ 오류: {response.json()['detail']}")
            except Exception as e:
                st.error(f"❌ API 오류: {str(e)}")
    
    # 샘플 JSON 다운로드
    st.markdown("---")
    st.subheader("📝 샘플 형식")
    
    sample_json = [
        {
            "title": "포스트 제목 1",
            "content": "포스트 내용 1",
            "category": "카테고리",
            "tags": ["태그1", "태그2"],
            "visibility": "public"
        },
        {
            "title": "포스트 제목 2",
            "content": "포스트 내용 2",
            "category": "카테고리",
            "tags": ["태그3", "태그4"],
            "visibility": "private"
        }
    ]
    
    st.json(sample_json)
    
    # 샘플 다운로드 버튼
    st.download_button(
        label="📥 샘플 JSON 다운로드",
        data=json.dumps(sample_json, ensure_ascii=False, indent=2),
        file_name="sample_posts.json",
        mime="application/json"
    )

with tab3:
    st.header("큐 관리")
    
    # 큐 목록 조회
    if st.button("🔄 큐 새로고침"):
        st.rerun()
    
    try:
        response = requests.get(f"{API_URL}/queue/list")
        queue_data = response.json()
        
        if queue_data['total'] > 0:
            st.info(f"📬 큐에 {queue_data['total']}개의 포스트가 대기 중입니다")
            
            # 큐 포스트 목록
            for post in queue_data['posts']:
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.write(f"**{post.get('title', '제목 없음')}**")
                with col2:
                    st.write(post.get('visibility', 'public'))
                with col3:
                    if st.button("삭제", key=f"del_{post['queue_id']}"):
                        # 삭제 로직 추가 필요
                        st.warning("삭제 기능 구현 예정")
            
            # 큐 처리 버튼
            if st.button("▶️ 큐 처리 시작", type="primary"):
                response = requests.post(f"{API_URL}/queue/process")
                if response.status_code == 200:
                    result = response.json()
                    st.success(f"✅ {result['message']}")
                    st.session_state.task_ids.append(result['task_id'])
        else:
            st.info("📭 큐가 비어있습니다")
    except Exception as e:
        st.error(f"❌ 큐 조회 실패: {str(e)}")

with tab4:
    st.header("설정")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🔧 기본 설정")
        
        # API 서버 설정
        api_url = st.text_input("API 서버 URL", value=API_URL)
        
        # 자동 새로고침
        auto_refresh = st.checkbox("작업 상태 자동 새로고침")
        if auto_refresh:
            refresh_interval = st.slider("새로고침 간격 (초)", 5, 60, 10)
            time.sleep(refresh_interval)
            st.rerun()
    
    with col2:
        st.subheader("📊 통계")
        
        # 작업 통계
        total_tasks = len(st.session_state.task_ids)
        st.metric("전체 작업", total_tasks)
        
        if st.button("🗑️ 작업 기록 초기화"):
            st.session_state.task_ids = []
            st.success("✅ 작업 기록이 초기화되었습니다")
            st.rerun()

# 푸터
st.markdown("---")
st.markdown("💡 **도움말**: 먼저 터미널에서 `python tistory_login.py`를 실행하여 로그인하세요")
st.markdown("🚀 **API 서버 실행**: `python web_app.py`")
st.markdown("🎨 **UI 실행**: `streamlit run streamlit_ui.py`")