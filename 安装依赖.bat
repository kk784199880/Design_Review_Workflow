@echo off
chcp 65001 >nul
title 安装依赖 - 设计学文献综述工作台

echo ========================================
echo   安装依赖 - 设计学文献综述工作台
echo   Design Review Workbench v0.4.3
echo ========================================
echo.

:: 进入项目根目录
cd /d "%~dp0"

:: 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Python，请先安装 Python 3.10 或更高版本。
    echo 下载地址：https://www.python.org/downloads/
    echo 安装时请勾选 "Add Python to PATH"。
    echo.
    pause
    exit /b 1
)

echo [检测] Python 版本：
python --version
echo.

:: 检查 requirements.txt
if not exist "requirements.txt" (
    echo [错误] 未找到 requirements.txt 文件，请确认文件存在。
    pause
    exit /b 1
)

:: 安装依赖
echo [安装] 正在安装依赖，请稍候...
echo.
python -m pip install -r requirements.txt

:: 检查结果
if errorlevel 1 (
    echo.
    echo [错误] 依赖安装失败，请检查网络连接或尝试手动安装。
    echo 手动安装命令：pip install -r requirements.txt
    echo.
    pause
    exit /b 1
)

echo.
echo ========================================
echo   依赖安装完成！
echo   现在可以双击"启动文献综述工作台.bat"打开系统。
echo ========================================
echo.
pause
