"""
초간단 GUI 버전 - 키워드만 입력하면 끝!
tkinter를 사용한 데스크톱 애플리케이션
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import asyncio
import json
from pathlib import Path
from datetime import datetime
from auto_blog_system import AutoBlogSystem

class EasyBlogGUI:
    """초간단 블로그 자동화 GUI"""
    
    def __init__(self):
        self.system = AutoBlogSystem()
        self.setup_gui()
        self.check_setup()
    
    def setup_gui(self):
        """GUI 설정"""
        # 메인 윈도우
        self.root = tk.Tk()
        self.root.title("🤖 AI 블로그 자동화 - 키워드만 입력하세요!")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f0f0')
        
        # 스타일 설정
        style = ttk.Style()
        style.theme_use('clam')
        
        # 헤더
        header_frame = tk.Frame(self.root, bg='#4a90e2', height=80)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame,
            text="🚀 AI 자동 블로그 시스템",
            font=('Arial', 24, 'bold'),
            bg='#4a90e2',
            fg='white'
        )
        title_label.pack(pady=20)
        
        # 메인 컨테이너
        main_container = tk.Frame(self.root, bg='#f0f0f0')
        main_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # 왼쪽 패널 - 입력
        left_panel = tk.Frame(main_container, bg='white', relief='raised', bd=1)
        left_panel.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        # 키워드 입력 섹션
        input_frame = tk.Frame(left_panel, bg='white')
        input_frame.pack(padx=20, pady=20)
        
        tk.Label(
            input_frame,
            text="✏️ 블로그 주제 키워드",
            font=('Arial', 14, 'bold'),
            bg='white'
        ).pack(anchor='w', pady=(0, 10))
        
        self.keyword_entry = tk.Entry(
            input_frame,
            font=('Arial', 12),
            width=30
        )
        self.keyword_entry.pack(fill='x', pady=(0, 10))
        self.keyword_entry.bind('<Return>', lambda e: self.process_keyword())
        
        # 템플릿 선택
        tk.Label(
            input_frame,
            text="📝 글 스타일",
            font=('Arial', 12),
            bg='white'
        ).pack(anchor='w', pady=(10, 5))
        
        self.template_var = tk.StringVar(value="tech_blog")
        templates = [
            ("기술 블로그", "tech_blog"),
            ("라이프스타일", "lifestyle"),
            ("리뷰", "review"),
            ("튜토리얼", "tutorial")
        ]
        
        for text, value in templates:
            tk.Radiobutton(
                input_frame,
                text=text,
                variable=self.template_var,
                value=value,
                bg='white',
                font=('Arial', 10)
            ).pack(anchor='w')
        
        # 버튼들
        button_frame = tk.Frame(input_frame, bg='white')
        button_frame.pack(pady=20)
        
        self.process_btn = tk.Button(
            button_frame,
            text="🚀 자동 작성 & 업로드",
            command=self.process_keyword,
            bg='#4CAF50',
            fg='white',
            font=('Arial', 12, 'bold'),
            padx=20,
            pady=10,
            cursor='hand2'
        )
        self.process_btn.pack()
        
        # 오른쪽 패널 - 결과
        right_panel = tk.Frame(main_container, bg='white', relief='raised', bd=1)
        right_panel.pack(side='right', fill='both', expand=True)
        
        result_label = tk.Label(
            right_panel,
            text="📊 처리 결과",
            font=('Arial', 14, 'bold'),
            bg='white'
        )
        result_label.pack(padx=20, pady=(20, 10))
        
        # 결과 텍스트
        self.result_text = scrolledtext.ScrolledText(
            right_panel,
            wrap=tk.WORD,
            width=40,
            height=20,
            font=('Courier', 10)
        )
        self.result_text.pack(padx=20, pady=(0, 20), fill='both', expand=True)
        
        # 상태바
        self.status_bar = tk.Label(
            self.root,
            text="✅ 준비됨",
            bd=1,
            relief='sunken',
            anchor='w',
            bg='#e0e0e0'
        )
        self.status_bar.pack(side='bottom', fill='x')
        
        # 진행 바
        self.progress = ttk.Progressbar(
            self.root,
            mode='indeterminate'
        )
    
    def check_setup(self):
        """초기 설정 확인"""
        messages = []
        
        # 티스토리 로그인 확인
        if not self.system.tistory_poster.context_file.exists():
            messages.append("⚠️ 티스토리 로그인 필요")
            messages.append("터미널에서: python tistory_login.py")
        
        # OpenAI API 키 확인
        if not self.system.config.get("openai_api_key"):
            messages.append("⚠️ OpenAI API 키 필요")
            self.ask_api_key()
        
        if messages:
            self.log_message("\n".join(messages))
        else:
            self.log_message("✅ 모든 설정 완료!\n키워드를 입력하고 버튼을 누르세요.")
    
    def ask_api_key(self):
        """API 키 입력 대화상자"""
        dialog = tk.Toplevel(self.root)
        dialog.title("API 키 설정")
        dialog.geometry("400x150")
        
        tk.Label(
            dialog,
            text="OpenAI API 키를 입력하세요:",
            font=('Arial', 12)
        ).pack(pady=10)
        
        api_entry = tk.Entry(dialog, width=40, show='*')
        api_entry.pack(pady=10)
        
        def save_key():
            api_key = api_entry.get().strip()
            if api_key:
                self.system.config["openai_api_key"] = api_key
                self.system.save_config()
                self.system.ai_generator.api_key = api_key
                messagebox.showinfo("성공", "API 키가 저장되었습니다!")
                dialog.destroy()
        
        tk.Button(
            dialog,
            text="저장",
            command=save_key,
            bg='#4CAF50',
            fg='white'
        ).pack(pady=10)
    
    def process_keyword(self):
        """키워드 처리"""
        keyword = self.keyword_entry.get().strip()
        
        if not keyword:
            messagebox.showwarning("입력 필요", "키워드를 입력하세요!")
            return
        
        # 버튼 비활성화
        self.process_btn.config(state='disabled')
        self.status_bar.config(text="🔄 처리 중...")
        self.progress.pack(side='bottom', fill='x')
        self.progress.start()
        
        # 백그라운드 스레드에서 실행
        thread = threading.Thread(
            target=self.process_in_background,
            args=(keyword, self.template_var.get())
        )
        thread.daemon = True
        thread.start()
    
    def process_in_background(self, keyword, template):
        """백그라운드 처리"""
        try:
            # 로그 시작
            self.log_message(f"\n{'='*50}")
            self.log_message(f"🚀 시작: {keyword}")
            self.log_message(f"📝 템플릿: {template}")
            self.log_message("🤖 AI가 글을 작성 중...")
            
            # 비동기 처리
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            result = loop.run_until_complete(
                self.system.process_keyword(keyword, template)
            )
            
            loop.close()
            
            # 결과 표시
            if result.get("status") == "completed":
                content = result.get("content", {})
                self.log_message(f"✅ 완료: {content.get('title', 'Unknown')}")
                self.log_message(f"태그: {', '.join(content.get('tags', []))}")
                
                if result.get("uploaded"):
                    self.log_message("✅ 티스토리 업로드 성공!")
                    
                    # 성공 알림
                    self.root.after(0, lambda: messagebox.showinfo(
                        "성공",
                        f"포스트가 업로드되었습니다!\n\n제목: {content.get('title', '')}"
                    ))
                else:
                    self.log_message("⚠️ 업로드 실패 (로그인 확인)")
            else:
                self.log_message(f"❌ 실패: {result.get('error', 'Unknown error')}")
                
                # 실패 알림
                self.root.after(0, lambda: messagebox.showerror(
                    "오류",
                    f"처리 실패: {result.get('error', 'Unknown error')}"
                ))
            
        except Exception as e:
            self.log_message(f"❌ 오류: {str(e)}")
            
            self.root.after(0, lambda: messagebox.showerror(
                "오류",
                f"처리 중 오류 발생: {str(e)}"
            ))
        
        finally:
            # UI 복원
            self.root.after(0, self.restore_ui)
    
    def restore_ui(self):
        """UI 복원"""
        self.process_btn.config(state='normal')
        self.status_bar.config(text="✅ 준비됨")
        self.progress.stop()
        self.progress.pack_forget()
        self.keyword_entry.delete(0, tk.END)
    
    def log_message(self, message):
        """로그 메시지 추가"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {message}\n"
        
        self.root.after(0, lambda: self.result_text.insert(tk.END, formatted_message))
        self.root.after(0, lambda: self.result_text.see(tk.END))
    
    def run(self):
        """GUI 실행"""
        self.root.mainloop()


# 더 간단한 실행기
class QuickLauncher:
    """원클릭 실행기"""
    
    @staticmethod
    def run():
        """단순 실행"""
        print("""
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║     🤖 AI 블로그 자동화 시스템 시작!                      ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
        """)
        
        # GUI 실행
        app = EasyBlogGUI()
        app.run()


if __name__ == "__main__":
    # 가장 간단한 실행
    QuickLauncher.run()