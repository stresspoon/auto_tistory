"""
설치 및 패키징 설정
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="ai-blog-automation",
    version="2.0.0",
    author="AI Blog Automation",
    description="AI 기반 티스토리 자동 블로그 시스템",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/ai-blog-automation",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=[
        "playwright>=1.40.0",
        "openai>=1.0.0",
        "fastapi>=0.100.0",
        "uvicorn>=0.23.0",
        "streamlit>=1.28.0",
        "pydantic>=2.0.0",
        "requests>=2.31.0",
        "schedule>=1.2.0",
        "tiktoken>=0.5.0",
    ],
    entry_points={
        "console_scripts": [
            "ai-blog=auto_blog_system:main",
            "ai-blog-gui=easy_blog_gui:QuickLauncher.run",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["*.json", "*.md", "*.txt"],
    },
)