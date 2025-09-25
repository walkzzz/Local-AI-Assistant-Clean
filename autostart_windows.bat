@echo off
chcp 65001 >nul
echo 🚀 Local AI Assistant 自动启动脚本
echo ========================================

REM 设置工作目录
cd /d "%~dp0"

REM 检查并启动 Ollama 服务
echo 📋 检查 Ollama 服务...
curl -s http://127.0.0.1:11434/api/tags >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠️  Ollama 服务未运行，尝试启动...
    start /b ollama serve
    timeout /t 5 /nobreak >nul
)

REM 检查 Ollama 是否启动成功
echo ⏳ 等待 Ollama 服务准备就绪...
:check_ollama
curl -s http://127.0.0.1:11434/api/tags >nul 2>&1
if %errorlevel% neq 0 (
    timeout /t 2 /nobreak >nul
    goto check_ollama
)
echo ✅ Ollama 服务已就绪

REM 可选：启动 Milvus 服务
echo 🤔 是否启动 Milvus 服务？(自动跳过，如需要请手动启动)
REM docker start milvus-standalone >nul 2>&1

REM 激活虚拟环境并启动 AI Assistant
echo 🎯 启动 Local AI Assistant...
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
    python main.py
) else (
    python main.py
)

pause