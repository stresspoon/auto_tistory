"""
모던 UI 버전 - CustomTkinter 기반
세련된 다크 테마와 애니메이션 효과
"""

import customtkinter as ctk
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import messagebox
import threading
import asyncio
import json
from pathlib import Path
from datetime import datetime
import time
from typing import Optional, Dict, List
from auto_blog_system import AutoBlogSystem

# 디자인 시스템 설정
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class ModernBlogUI:
    """현대적인 블로그 자동화 UI"""
    
    # 색상 팔레트
    COLORS = {
        'bg_primary': '#0F0F0F',
        'bg_secondary': '#1A1A1A', 
        'bg_card': '#242424',
        'accent': '#3B82F6',
        'accent_hover': '#2563EB',
        'success': '#10B981',
        'error': '#EF4444',
        'warning': '#F59E0B',
        'text_primary': '#FFFFFF',
        'text_secondary': '#A1A1AA',
        'border': '#27272A'
    }
    
    def __init__(self):
        self.system = AutoBlogSystem()
        self.current_page = "dashboard"
        self.setup_window()
        self.setup_styles()
        self.create_layout()
        self.check_initial_setup()
        
    def setup_window(self):
        """메인 윈도우 설정"""
        self.root = ctk.CTk()
        self.root.title("AI Blog Automation Pro")
        self.root.geometry("1200x800")
        
        # 윈도우 중앙 배치
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        
        # 최소 크기 설정
        self.root.minsize(1000, 700)
        
    def setup_styles(self):
        """커스텀 스타일 설정"""
        self.fonts = {
            'title': ('SF Pro Display', 28, 'bold'),
            'heading': ('SF Pro Display', 20, 'bold'),
            'subheading': ('SF Pro Display', 16, 'bold'),
            'body': ('SF Pro Text', 14),
            'small': ('SF Pro Text', 12),
            'mono': ('SF Mono', 12)
        }
        
    def create_layout(self):
        """메인 레이아웃 생성"""
        # 컨테이너
        self.main_container = ctk.CTkFrame(self.root, fg_color=self.COLORS['bg_primary'])
        self.main_container.pack(fill="both", expand=True)
        
        # 사이드바
        self.create_sidebar()
        
        # 콘텐츠 영역
        self.content_frame = ctk.CTkFrame(
            self.main_container,
            fg_color=self.COLORS['bg_secondary'],
            corner_radius=0
        )
        self.content_frame.pack(side="right", fill="both", expand=True)
        
        # 대시보드 표시
        self.show_dashboard()
        
    def create_sidebar(self):
        """사이드바 생성"""
        self.sidebar = ctk.CTkFrame(
            self.main_container,
            width=280,
            fg_color=self.COLORS['bg_card'],
            corner_radius=0
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        
        # 로고/타이틀
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.pack(pady=(30, 40), padx=20)
        
        ctk.CTkLabel(
            logo_frame,
            text="🤖",
            font=('SF Pro Display', 40)
        ).pack()
        
        ctk.CTkLabel(
            logo_frame,
            text="AI Blog Pro",
            font=self.fonts['heading'],
            text_color=self.COLORS['text_primary']
        ).pack()
        
        # 네비게이션 버튼들
        nav_buttons = [
            ("🏠", "대시보드", self.show_dashboard),
            ("✍️", "새 포스트", self.show_new_post),
            ("📊", "히스토리", self.show_history),
            ("⚙️", "설정", self.show_settings)
        ]
        
        for icon, text, command in nav_buttons:
            btn = ctk.CTkButton(
                self.sidebar,
                text=f"{icon}  {text}",
                font=self.fonts['body'],
                height=50,
                fg_color="transparent",
                hover_color=self.COLORS['bg_secondary'],
                anchor="w",
                command=command
            )
            btn.pack(pady=5, padx=20, fill="x")
        
        # 하단 상태
        status_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        status_frame.pack(side="bottom", pady=20, padx=20, fill="x")
        
        self.status_label = ctk.CTkLabel(
            status_frame,
            text="✅ 준비됨",
            font=self.fonts['small'],
            text_color=self.COLORS['success']
        )
        self.status_label.pack()
        
    def show_dashboard(self):
        """대시보드 페이지"""
        self.clear_content()
        self.current_page = "dashboard"
        
        # 헤더
        header = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        header.pack(pady=(30, 20), padx=40, fill="x")
        
        ctk.CTkLabel(
            header,
            text="대시보드",
            font=self.fonts['title'],
            text_color=self.COLORS['text_primary']
        ).pack(side="left")
        
        # 시간 표시
        time_label = ctk.CTkLabel(
            header,
            text=datetime.now().strftime("%Y년 %m월 %d일"),
            font=self.fonts['body'],
            text_color=self.COLORS['text_secondary']
        )
        time_label.pack(side="right")
        
        # 통계 카드들
        stats_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        stats_frame.pack(pady=20, padx=40, fill="x")
        
        stats = [
            ("오늘 포스트", "3", self.COLORS['success']),
            ("이번 주", "12", self.COLORS['accent']),
            ("전체", "156", self.COLORS['warning'])
        ]
        
        for title, value, color in stats:
            card = self.create_stat_card(stats_frame, title, value, color)
            card.pack(side="left", padx=10, fill="both", expand=True)
        
        # 빠른 작성 카드
        quick_frame = ctk.CTkFrame(
            self.content_frame,
            fg_color=self.COLORS['bg_card'],
            corner_radius=15
        )
        quick_frame.pack(pady=20, padx=40, fill="both", expand=True)
        
        ctk.CTkLabel(
            quick_frame,
            text="✨ 빠른 작성",
            font=self.fonts['subheading'],
            text_color=self.COLORS['text_primary']
        ).pack(pady=(20, 10), padx=30, anchor="w")
        
        # 키워드 입력
        self.quick_entry = ctk.CTkEntry(
            quick_frame,
            placeholder_text="키워드를 입력하세요...",
            font=self.fonts['body'],
            height=50
        )
        self.quick_entry.pack(pady=10, padx=30, fill="x")
        
        # 빠른 작성 버튼
        quick_btn = ctk.CTkButton(
            quick_frame,
            text="🚀 즉시 작성 & 발행",
            font=self.fonts['body'],
            height=45,
            fg_color=self.COLORS['accent'],
            hover_color=self.COLORS['accent_hover'],
            command=self.quick_post
        )
        quick_btn.pack(pady=(10, 20), padx=30)
        
        # 최근 포스트
        recent_frame = ctk.CTkFrame(
            self.content_frame,
            fg_color=self.COLORS['bg_card'],
            corner_radius=15
        )
        recent_frame.pack(pady=20, padx=40, fill="both", expand=True)
        
        ctk.CTkLabel(
            recent_frame,
            text="📝 최근 포스트",
            font=self.fonts['subheading'],
            text_color=self.COLORS['text_primary']
        ).pack(pady=(20, 10), padx=30, anchor="w")
        
        # 최근 포스트 리스트 (예시)
        self.create_recent_posts_list(recent_frame)
        
    def create_stat_card(self, parent, title, value, color):
        """통계 카드 생성"""
        card = ctk.CTkFrame(
            parent,
            fg_color=self.COLORS['bg_card'],
            corner_radius=15,
            height=120
        )
        
        ctk.CTkLabel(
            card,
            text=title,
            font=self.fonts['small'],
            text_color=self.COLORS['text_secondary']
        ).pack(pady=(20, 5))
        
        ctk.CTkLabel(
            card,
            text=value,
            font=('SF Pro Display', 36, 'bold'),
            text_color=color
        ).pack()
        
        return card
        
    def create_recent_posts_list(self, parent):
        """최근 포스트 리스트"""
        # 히스토리에서 최근 포스트 가져오기
        history_files = sorted(self.system.history_path.glob("*.json"), reverse=True)[:5]
        
        if not history_files:
            ctk.CTkLabel(
                parent,
                text="아직 작성된 포스트가 없습니다",
                font=self.fonts['body'],
                text_color=self.COLORS['text_secondary']
            ).pack(pady=20)
            return
        
        for history_file in history_files:
            with open(history_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            post_frame = ctk.CTkFrame(
                parent,
                fg_color=self.COLORS['bg_secondary'],
                corner_radius=10
            )
            post_frame.pack(pady=5, padx=30, fill="x")
            
            # 상태 아이콘
            status = "✅" if data.get("status") == "completed" else "❌"
            
            ctk.CTkLabel(
                post_frame,
                text=status,
                font=self.fonts['body']
            ).pack(side="left", padx=10)
            
            # 제목
            title = data.get("content", {}).get("title", "Unknown") if data.get("content") else "Unknown"
            ctk.CTkLabel(
                post_frame,
                text=title[:50] + "..." if len(title) > 50 else title,
                font=self.fonts['body'],
                text_color=self.COLORS['text_primary']
            ).pack(side="left", padx=10, pady=10)
            
    def show_new_post(self):
        """새 포스트 작성 페이지"""
        self.clear_content()
        self.current_page = "new_post"
        
        # 헤더
        header = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        header.pack(pady=(30, 20), padx=40, fill="x")
        
        ctk.CTkLabel(
            header,
            text="새 포스트 작성",
            font=self.fonts['title'],
            text_color=self.COLORS['text_primary']
        ).pack(side="left")
        
        # 메인 컨테이너
        main_frame = ctk.CTkFrame(
            self.content_frame,
            fg_color=self.COLORS['bg_card'],
            corner_radius=15
        )
        main_frame.pack(pady=20, padx=40, fill="both", expand=True)
        
        # 키워드 섹션
        ctk.CTkLabel(
            main_frame,
            text="📝 키워드",
            font=self.fonts['subheading'],
            text_color=self.COLORS['text_primary']
        ).grid(row=0, column=0, pady=(30, 10), padx=30, sticky="w")
        
        self.keyword_entry = ctk.CTkEntry(
            main_frame,
            placeholder_text="블로그 주제를 입력하세요...",
            font=self.fonts['body'],
            height=50,
            width=500
        )
        self.keyword_entry.grid(row=1, column=0, pady=10, padx=30, sticky="ew")
        
        # 템플릿 선택
        ctk.CTkLabel(
            main_frame,
            text="🎨 템플릿",
            font=self.fonts['subheading'],
            text_color=self.COLORS['text_primary']
        ).grid(row=2, column=0, pady=(20, 10), padx=30, sticky="w")
        
        template_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        template_frame.grid(row=3, column=0, padx=30, sticky="w")
        
        self.template_var = tk.StringVar(value="tech_blog")
        templates = [
            ("💻 기술 블로그", "tech_blog"),
            ("🌟 라이프스타일", "lifestyle"),
            ("⭐ 리뷰", "review"),
            ("📚 튜토리얼", "tutorial")
        ]
        
        for i, (text, value) in enumerate(templates):
            btn = ctk.CTkRadioButton(
                template_frame,
                text=text,
                variable=self.template_var,
                value=value,
                font=self.fonts['body']
            )
            btn.grid(row=i//2, column=i%2, padx=10, pady=5, sticky="w")
        
        # 고급 옵션
        advanced_frame = ctk.CTkFrame(
            main_frame,
            fg_color=self.COLORS['bg_secondary'],
            corner_radius=10
        )
        advanced_frame.grid(row=4, column=0, pady=20, padx=30, sticky="ew")
        
        ctk.CTkLabel(
            advanced_frame,
            text="⚙️ 고급 옵션",
            font=self.fonts['body'],
            text_color=self.COLORS['text_secondary']
        ).pack(pady=(10, 5), padx=20, anchor="w")
        
        self.auto_upload_var = tk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            advanced_frame,
            text="자동 업로드",
            variable=self.auto_upload_var,
            font=self.fonts['small']
        ).pack(pady=5, padx=20, anchor="w")
        
        # 작성 버튼
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.grid(row=5, column=0, pady=20, padx=30)
        
        self.generate_btn = ctk.CTkButton(
            btn_frame,
            text="🚀 AI 작성 시작",
            font=self.fonts['body'],
            height=50,
            width=200,
            fg_color=self.COLORS['accent'],
            hover_color=self.COLORS['accent_hover'],
            command=self.generate_post
        )
        self.generate_btn.pack(side="left", padx=5)
        
        # 진행률 표시
        self.progress_frame = ctk.CTkFrame(
            main_frame,
            fg_color=self.COLORS['bg_secondary'],
            corner_radius=10
        )
        
        self.progress_label = ctk.CTkLabel(
            self.progress_frame,
            text="",
            font=self.fonts['body'],
            text_color=self.COLORS['text_primary']
        )
        
        self.progress_bar = ctk.CTkProgressBar(
            self.progress_frame,
            width=500,
            height=20,
            progress_color=self.COLORS['accent']
        )
        
    def show_history(self):
        """히스토리 페이지"""
        self.clear_content()
        self.current_page = "history"
        
        # 헤더
        header = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        header.pack(pady=(30, 20), padx=40, fill="x")
        
        ctk.CTkLabel(
            header,
            text="포스팅 히스토리",
            font=self.fonts['title'],
            text_color=self.COLORS['text_primary']
        ).pack(side="left")
        
        # 히스토리 컨테이너
        history_container = ctk.CTkScrollableFrame(
            self.content_frame,
            fg_color=self.COLORS['bg_card'],
            corner_radius=15
        )
        history_container.pack(pady=20, padx=40, fill="both", expand=True)
        
        # 히스토리 로드
        history_files = sorted(self.system.history_path.glob("*.json"), reverse=True)
        
        if not history_files:
            ctk.CTkLabel(
                history_container,
                text="아직 작성된 포스트가 없습니다",
                font=self.fonts['body'],
                text_color=self.COLORS['text_secondary']
            ).pack(pady=50)
            return
        
        for history_file in history_files:
            with open(history_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 히스토리 카드
            card = ctk.CTkFrame(
                history_container,
                fg_color=self.COLORS['bg_secondary'],
                corner_radius=10
            )
            card.pack(pady=10, padx=20, fill="x")
            
            # 좌측 정보
            left_frame = ctk.CTkFrame(card, fg_color="transparent")
            left_frame.pack(side="left", fill="x", expand=True)
            
            # 상태와 제목
            status_color = self.COLORS['success'] if data.get("status") == "completed" else self.COLORS['error']
            status_text = "✅ 완료" if data.get("status") == "completed" else "❌ 실패"
            
            ctk.CTkLabel(
                left_frame,
                text=status_text,
                font=self.fonts['small'],
                text_color=status_color
            ).pack(anchor="w", padx=20, pady=(10, 0))
            
            title = data.get("content", {}).get("title", "Unknown") if data.get("content") else "Unknown"
            ctk.CTkLabel(
                left_frame,
                text=title,
                font=self.fonts['body'],
                text_color=self.COLORS['text_primary']
            ).pack(anchor="w", padx=20, pady=(5, 10))
            
            # 우측 시간
            if data.get("completed_at"):
                time_str = datetime.fromisoformat(data["completed_at"]).strftime("%Y-%m-%d %H:%M")
                ctk.CTkLabel(
                    card,
                    text=time_str,
                    font=self.fonts['small'],
                    text_color=self.COLORS['text_secondary']
                ).pack(side="right", padx=20)
                
    def show_settings(self):
        """설정 페이지"""
        self.clear_content()
        self.current_page = "settings"
        
        # 헤더
        header = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        header.pack(pady=(30, 20), padx=40, fill="x")
        
        ctk.CTkLabel(
            header,
            text="설정",
            font=self.fonts['title'],
            text_color=self.COLORS['text_primary']
        ).pack(side="left")
        
        # 설정 컨테이너
        settings_frame = ctk.CTkFrame(
            self.content_frame,
            fg_color=self.COLORS['bg_card'],
            corner_radius=15
        )
        settings_frame.pack(pady=20, padx=40, fill="both", expand=True)
        
        # API 키 설정
        ctk.CTkLabel(
            settings_frame,
            text="🔑 API 설정",
            font=self.fonts['subheading'],
            text_color=self.COLORS['text_primary']
        ).pack(pady=(30, 10), padx=30, anchor="w")
        
        api_frame = ctk.CTkFrame(
            settings_frame,
            fg_color=self.COLORS['bg_secondary'],
            corner_radius=10
        )
        api_frame.pack(pady=10, padx=30, fill="x")
        
        ctk.CTkLabel(
            api_frame,
            text="OpenAI API Key",
            font=self.fonts['body'],
            text_color=self.COLORS['text_secondary']
        ).pack(pady=(10, 5), padx=20, anchor="w")
        
        self.api_entry = ctk.CTkEntry(
            api_frame,
            placeholder_text="sk-...",
            font=self.fonts['mono'],
            show="*",
            height=40
        )
        self.api_entry.pack(pady=(0, 10), padx=20, fill="x")
        
        if self.system.config.get("openai_api_key"):
            self.api_entry.insert(0, self.system.config["openai_api_key"])
        
        # 저장 버튼
        save_btn = ctk.CTkButton(
            settings_frame,
            text="💾 설정 저장",
            font=self.fonts['body'],
            height=45,
            fg_color=self.COLORS['success'],
            hover_color="#059669",
            command=self.save_settings
        )
        save_btn.pack(pady=20)
        
        # 테마 설정
        ctk.CTkLabel(
            settings_frame,
            text="🎨 테마",
            font=self.fonts['subheading'],
            text_color=self.COLORS['text_primary']
        ).pack(pady=(20, 10), padx=30, anchor="w")
        
        theme_frame = ctk.CTkFrame(
            settings_frame,
            fg_color=self.COLORS['bg_secondary'],
            corner_radius=10
        )
        theme_frame.pack(pady=10, padx=30, fill="x")
        
        self.theme_var = tk.StringVar(value="dark")
        
        ctk.CTkRadioButton(
            theme_frame,
            text="🌙 다크 모드",
            variable=self.theme_var,
            value="dark",
            font=self.fonts['body'],
            command=lambda: ctk.set_appearance_mode("dark")
        ).pack(pady=10, padx=20, anchor="w")
        
        ctk.CTkRadioButton(
            theme_frame,
            text="☀️ 라이트 모드",
            variable=self.theme_var,
            value="light",
            font=self.fonts['body'],
            command=lambda: ctk.set_appearance_mode("light")
        ).pack(pady=(0, 10), padx=20, anchor="w")
        
    def clear_content(self):
        """콘텐츠 영역 초기화"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
            
    def check_initial_setup(self):
        """초기 설정 확인"""
        if not self.system.config.get("openai_api_key"):
            self.show_settings()
            messagebox.showinfo(
                "설정 필요",
                "OpenAI API 키를 설정해주세요."
            )
        elif not self.system.tistory_poster.context_file.exists():
            response = messagebox.askyesno(
                "로그인 필요",
                "티스토리 로그인이 필요합니다.\n지금 로그인하시겠습니까?"
            )
            if response:
                self.run_tistory_login()
                
    def run_tistory_login(self):
        """티스토리 로그인 실행"""
        def login_thread():
            import subprocess
            subprocess.run(["python", "tistory_login.py"])
            self.root.after(0, lambda: messagebox.showinfo(
                "완료",
                "로그인이 완료되었습니다."
            ))
        
        thread = threading.Thread(target=login_thread)
        thread.daemon = True
        thread.start()
        
    def quick_post(self):
        """빠른 포스트 작성"""
        keyword = self.quick_entry.get().strip()
        if not keyword:
            messagebox.showwarning("입력 필요", "키워드를 입력해주세요.")
            return
        
        self.quick_entry.delete(0, "end")
        self.process_keyword(keyword, "tech_blog")
        
    def generate_post(self):
        """포스트 생성"""
        keyword = self.keyword_entry.get().strip()
        if not keyword:
            messagebox.showwarning("입력 필요", "키워드를 입력해주세요.")
            return
        
        template = self.template_var.get()
        auto_upload = self.auto_upload_var.get()
        
        # UI 업데이트
        self.generate_btn.configure(state="disabled", text="⏳ 처리 중...")
        
        # 진행률 표시
        self.progress_frame.grid(row=6, column=0, pady=10, padx=30, sticky="ew")
        self.progress_label.pack(pady=(10, 5))
        self.progress_bar.pack(pady=(0, 10), padx=20)
        self.progress_bar.set(0)
        
        # 백그라운드 처리
        self.process_keyword(keyword, template, auto_upload)
        
    def process_keyword(self, keyword, template, auto_upload=True):
        """키워드 처리"""
        def process_thread():
            try:
                # 진행 상황 업데이트
                self.update_progress(0.2, "AI가 글을 작성 중...")
                
                # 비동기 처리
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
                result = loop.run_until_complete(
                    self.system.process_keyword(keyword, template, auto_upload)
                )
                
                loop.close()
                
                # 결과 처리
                if result.get("status") == "completed":
                    self.update_progress(1.0, "✅ 완료!")
                    
                    self.root.after(0, lambda: messagebox.showinfo(
                        "성공",
                        f"포스트가 {'업로드' if result.get('uploaded') else '생성'}되었습니다!"
                    ))
                    
                    # 대시보드로 돌아가기
                    self.root.after(2000, self.show_dashboard)
                else:
                    self.update_progress(0, f"❌ 실패: {result.get('error', 'Unknown')}")
                    
                    self.root.after(0, lambda: messagebox.showerror(
                        "오류",
                        f"처리 실패: {result.get('error', 'Unknown error')}"
                    ))
                    
            except Exception as e:
                self.update_progress(0, f"❌ 오류: {str(e)}")
                
                self.root.after(0, lambda: messagebox.showerror(
                    "오류",
                    f"처리 중 오류: {str(e)}"
                ))
            
            finally:
                # UI 복원
                self.root.after(0, self.restore_ui)
        
        thread = threading.Thread(target=process_thread)
        thread.daemon = True
        thread.start()
        
    def update_progress(self, value, text):
        """진행률 업데이트"""
        self.root.after(0, lambda: self.progress_bar.set(value))
        self.root.after(0, lambda: self.progress_label.configure(text=text))
        
    def restore_ui(self):
        """UI 복원"""
        if hasattr(self, 'generate_btn'):
            self.generate_btn.configure(state="normal", text="🚀 AI 작성 시작")
        if hasattr(self, 'keyword_entry'):
            self.keyword_entry.delete(0, "end")
            
    def save_settings(self):
        """설정 저장"""
        api_key = self.api_entry.get().strip()
        
        if api_key:
            self.system.config["openai_api_key"] = api_key
            self.system.save_config()
            self.system.ai_generator.api_key = api_key
            
            messagebox.showinfo("성공", "설정이 저장되었습니다.")
        else:
            messagebox.showwarning("경고", "API 키를 입력해주세요.")
            
    def run(self):
        """앱 실행"""
        self.root.mainloop()


# 스플래시 스크린
class SplashScreen:
    """로딩 스플래시 스크린"""
    
    def __init__(self):
        self.splash = ctk.CTk()
        self.splash.title("")
        self.splash.geometry("500x300")
        self.splash.overrideredirect(True)  # 타이틀바 제거
        
        # 중앙 배치
        self.splash.update_idletasks()
        width = self.splash.winfo_width()
        height = self.splash.winfo_height()
        x = (self.splash.winfo_screenwidth() // 2) - (width // 2)
        y = (self.splash.winfo_screenheight() // 2) - (height // 2)
        self.splash.geometry(f"{width}x{height}+{x}+{y}")
        
        # 배경
        main_frame = ctk.CTkFrame(
            self.splash,
            fg_color="#0F0F0F",
            corner_radius=20
        )
        main_frame.pack(fill="both", expand=True)
        
        # 로고
        ctk.CTkLabel(
            main_frame,
            text="🤖",
            font=('SF Pro Display', 60)
        ).pack(pady=(50, 20))
        
        # 타이틀
        ctk.CTkLabel(
            main_frame,
            text="AI Blog Automation Pro",
            font=('SF Pro Display', 24, 'bold'),
            text_color="#FFFFFF"
        ).pack()
        
        # 로딩 바
        self.progress = ctk.CTkProgressBar(
            main_frame,
            width=300,
            height=5,
            progress_color="#3B82F6"
        )
        self.progress.pack(pady=30)
        self.progress.set(0)
        
        # 로딩 텍스트
        self.loading_text = ctk.CTkLabel(
            main_frame,
            text="시스템 초기화 중...",
            font=('SF Pro Text', 12),
            text_color="#A1A1AA"
        )
        self.loading_text.pack()
        
    def animate_loading(self):
        """로딩 애니메이션"""
        steps = [
            (0.3, "모듈 로딩 중..."),
            (0.6, "AI 엔진 준비 중..."),
            (0.9, "UI 구성 중..."),
            (1.0, "시작 준비 완료!")
        ]
        
        for progress, text in steps:
            self.progress.set(progress)
            self.loading_text.configure(text=text)
            self.splash.update()
            time.sleep(0.5)
        
        time.sleep(0.3)
        self.splash.destroy()


if __name__ == "__main__":
    # 스플래시 스크린 표시
    splash = SplashScreen()
    splash.animate_loading()
    
    # 메인 앱 실행
    app = ModernBlogUI()
    app.run()