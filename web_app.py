"""
티스토리 자동 포스팅 웹 애플리케이션
FastAPI + Streamlit을 사용한 하이브리드 구조
"""

from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import asyncio
import json
import uuid
from pathlib import Path

from tistory_auto_post import TistoryAutoPoster

# FastAPI 앱 초기화
app = FastAPI(title="티스토리 자동 포스팅 API")

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 포스트 모델
class PostRequest(BaseModel):
    title: str
    content: str
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    visibility: str = "public"
    schedule_time: Optional[datetime] = None

class PostResponse(BaseModel):
    task_id: str
    status: str
    message: str

# 작업 상태 저장
tasks_db = {}

# TistoryAutoPoster 인스턴스
poster = TistoryAutoPoster()

@app.get("/")
async def root():
    """API 상태 확인"""
    return {
        "status": "active",
        "service": "티스토리 자동 포스팅 API",
        "version": "1.0.0"
    }

@app.get("/auth/status")
async def auth_status():
    """로그인 상태 확인"""
    is_logged_in = poster.context_file.exists()
    return {
        "logged_in": is_logged_in,
        "message": "로그인되어 있습니다" if is_logged_in else "로그인이 필요합니다"
    }

@app.post("/auth/login")
async def login():
    """로그인 프로세스 시작 (로컬에서만 가능)"""
    return {
        "message": "로그인은 로컬 클라이언트에서 실행해주세요",
        "instruction": "python tistory_login.py 실행"
    }

@app.post("/posts/create")
async def create_post(post: PostRequest, background_tasks: BackgroundTasks):
    """포스트 작성 요청"""
    # 로그인 확인
    if not poster.context_file.exists():
        raise HTTPException(status_code=401, detail="로그인이 필요합니다")
    
    # 작업 ID 생성
    task_id = str(uuid.uuid4())
    
    # 작업 상태 초기화
    tasks_db[task_id] = {
        "status": "pending",
        "message": "포스트 작성 대기 중",
        "created_at": datetime.now().isoformat()
    }
    
    # 백그라운드 작업 추가
    background_tasks.add_task(
        process_post_task,
        task_id,
        post.dict()
    )
    
    return PostResponse(
        task_id=task_id,
        status="pending",
        message="포스트 작성 작업이 시작되었습니다"
    )

async def process_post_task(task_id: str, post_data: dict):
    """백그라운드에서 포스트 작성 처리"""
    try:
        tasks_db[task_id]["status"] = "processing"
        tasks_db[task_id]["message"] = "포스트 작성 중..."
        
        # 포스트 작성
        result = await poster.create_post(**post_data)
        
        if result:
            tasks_db[task_id]["status"] = "completed"
            tasks_db[task_id]["message"] = "포스트가 성공적으로 발행되었습니다"
        else:
            tasks_db[task_id]["status"] = "failed"
            tasks_db[task_id]["message"] = "포스트 발행에 실패했습니다"
            
    except Exception as e:
        tasks_db[task_id]["status"] = "error"
        tasks_db[task_id]["message"] = f"오류 발생: {str(e)}"

@app.get("/posts/status/{task_id}")
async def get_task_status(task_id: str):
    """작업 상태 확인"""
    if task_id not in tasks_db:
        raise HTTPException(status_code=404, detail="작업을 찾을 수 없습니다")
    
    return tasks_db[task_id]

@app.post("/posts/bulk")
async def bulk_upload(posts: List[PostRequest], background_tasks: BackgroundTasks):
    """여러 포스트 일괄 업로드"""
    if not poster.context_file.exists():
        raise HTTPException(status_code=401, detail="로그인이 필요합니다")
    
    task_id = str(uuid.uuid4())
    
    tasks_db[task_id] = {
        "status": "pending",
        "message": f"{len(posts)}개 포스트 업로드 대기 중",
        "total": len(posts),
        "completed": 0,
        "created_at": datetime.now().isoformat()
    }
    
    background_tasks.add_task(
        process_bulk_task,
        task_id,
        [post.dict() for post in posts]
    )
    
    return PostResponse(
        task_id=task_id,
        status="pending",
        message=f"{len(posts)}개 포스트 업로드 작업이 시작되었습니다"
    )

async def process_bulk_task(task_id: str, posts_data: List[dict]):
    """백그라운드에서 일괄 업로드 처리"""
    try:
        tasks_db[task_id]["status"] = "processing"
        
        for i, post_data in enumerate(posts_data, 1):
            tasks_db[task_id]["message"] = f"{i}/{len(posts_data)} 처리 중..."
            
            result = await poster.create_post(**post_data)
            
            if result:
                tasks_db[task_id]["completed"] += 1
            
            await asyncio.sleep(5)  # 각 포스트 사이 대기
        
        tasks_db[task_id]["status"] = "completed"
        tasks_db[task_id]["message"] = f"{tasks_db[task_id]['completed']}/{len(posts_data)} 포스트 발행 완료"
        
    except Exception as e:
        tasks_db[task_id]["status"] = "error"
        tasks_db[task_id]["message"] = f"오류 발생: {str(e)}"

@app.get("/queue/list")
async def list_queue():
    """큐에 있는 포스트 목록"""
    queue_files = list(poster.posts_queue.glob("post_*.json"))
    
    posts = []
    for queue_file in queue_files:
        with open(queue_file, 'r', encoding='utf-8') as f:
            post = json.load(f)
            post["queue_id"] = queue_file.stem
            posts.append(post)
    
    return {
        "total": len(posts),
        "posts": posts
    }

@app.post("/queue/process")
async def process_queue(background_tasks: BackgroundTasks):
    """큐 처리 시작"""
    task_id = str(uuid.uuid4())
    
    queue_files = list(poster.posts_queue.glob("post_*.json"))
    
    if not queue_files:
        return {
            "message": "처리할 포스트가 없습니다",
            "total": 0
        }
    
    tasks_db[task_id] = {
        "status": "pending",
        "message": f"{len(queue_files)}개 포스트 처리 대기 중",
        "created_at": datetime.now().isoformat()
    }
    
    background_tasks.add_task(
        poster.process_queue
    )
    
    return PostResponse(
        task_id=task_id,
        status="pending",
        message=f"{len(queue_files)}개 포스트 처리가 시작되었습니다"
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)