@echo off
chcp 65001 >nul
title 设计学文献综述工作台

echo ========================================
echo   设计学文献综述工作台 v0.4.7
echo   Design Review Workbench
echo ========================================
echo.

:: ============================================================
:: System diagnostics
:: ============================================================
echo [诊断] 启动环境信息：
echo   当前工作目录：  %cd%
echo   启动脚本目录：  %~dp0
echo   入口文件：      %~dp0streamlit_app.py

if exist "%~dp0streamlit_app.py" (
    echo   streamlit_app.py：存在
) else (
    echo   streamlit_app.py：未找到！
    echo   [错误] 请确保启动脚本与 streamlit_app.py 在同一目录。
    pause
    exit /b 1
)

:: Check version from streamlit_app.py
findstr /c:"v0.4" "%~dp0streamlit_app.py" >nul 2>&1
if %errorlevel% equ 0 (
    for /f "tokens=2 delims=v" %%v in ('findstr /c:"Workbench" "%~dp0streamlit_app.py"') do (
        echo   检测到版本号：    v%%v
    )
)

:: Check new_project.py
if exist "%~dp0ui\pages\new_project.py" (
    echo   新建项目页文件：  ui\pages\new_project.py [存在]
) else (
    echo   新建项目页文件：  ui\pages\new_project.py [缺失！]
)

echo.

:: Check for multiple Design_Review_Workflow folders
set "FOUND_COUNT=0"
for /d %%d in ("%USERPROFILE%\*") do (
    echo %%~nxd | findstr /c:"Design_Review_Workflow" >nul 2>&1
    if not errorlevel 1 set /a FOUND_COUNT+=1
)
if %FOUND_COUNT% gtr 1 (
    echo [警告] 检测到可能存在多个 Design_Review_Workflow 版本！
    echo        请确认当前启动目录是否为最新版本：
    echo        %~dp0
    echo.
)

:: ============================================================
:: Clear stale Python bytecode caches
:: ============================================================
echo [清理] 正在清除 Python 字节码缓存...
set "PROJECT_ROOT=%~dp0"
for /d /r "%PROJECT_ROOT%" %%d in (__pycache__) do (
    if exist "%%d" rd /s /q "%%d" 2>nul
)
echo [清理] 缓存清除完毕。
echo.

:: ============================================================
:: Check Python
:: ============================================================
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Python，请先安装 Python 3.10 或更高版本。
    echo 下载地址：https://www.python.org/downloads/
    echo 安装时请勾选 "Add Python to PATH"。
    echo.
    pause
    exit /b 1
)

echo [检测] Python 已安装：
python --version
echo.

:: ============================================================
:: Check dependencies
:: ============================================================
python -c "import streamlit" >nul 2>&1
if errorlevel 1 (
    echo [提示] 检测到依赖尚未安装或安装不完整。
    echo.
    echo 请先双击运行 "安装依赖.bat" 安装所需依赖，
    echo 然后再启动本工作台。
    echo.
    pause
    exit /b 1
)

echo [检测] 依赖已安装。
echo.

:: ============================================================
:: Ensure Streamlit config
:: ============================================================
if not exist "%USERPROFILE%\.streamlit" mkdir "%USERPROFILE%\.streamlit"
if not exist "%USERPROFILE%\.streamlit\credentials.toml" (
    echo [general] > "%USERPROFILE%\.streamlit\credentials.toml"
    echo email = "" >> "%USERPROFILE%\.streamlit\credentials.toml"
)
if not exist "%USERPROFILE%\.streamlit\config.toml" (
    echo [browser] > "%USERPROFILE%\.streamlit\config.toml"
    echo gatherUsageStats = false >> "%USERPROFILE%\.streamlit\config.toml"
)

:: ============================================================
:: Check if already running
:: ============================================================
python -c "import socket; s=socket.socket(); s.settimeout(2); r=s.connect_ex(('localhost',8501)); s.close(); exit(r)" >nul 2>&1
if not errorlevel 1 (
    echo [检测] 服务已在运行，直接打开浏览器...
    start http://localhost:8501
    echo.
    echo 浏览器已打开，可以开始使用！
    echo 关闭此窗口可停止服务。
    echo.
    pause
    exit /b 0
)

echo ========================================
echo [启动] 正在启动 Streamlit 服务...
echo ========================================
echo.

:: Run Streamlit from the project directory
cd /d "%~dp0"
start "Streamlit 服务 - 请勿关闭" streamlit run streamlit_app.py

:: ============================================================
:: Wait for server
:: ============================================================
echo [等待] 等待服务启动...
set /a count=0
:wait_loop
ping -n 2 127.0.0.1 >nul
python -c "import socket; s=socket.socket(); s.settimeout(1); s.connect(('localhost',8501)); s.close()" >nul 2>&1
if not errorlevel 1 goto server_ready
set /a count+=1
if %count% geq 15 (
    echo.
    echo [超时] 服务启动超时，请检查 Streamlit 服务窗口中的错误信息。
    echo.
    pause
    exit /b 1
)
echo [等待] 仍在启动... (%count%/15)
goto wait_loop

:server_ready
echo [就绪] 服务已启动！
echo.

:: Open browser
echo [启动] 正在打开浏览器...
start http://localhost:8501

echo ========================================
echo   浏览器已打开，可以开始使用！
echo.
echo   如未自动打开，请手动在浏览器中访问：
echo   http://localhost:8501
echo.
echo   提示：
echo   - 关闭此窗口不会停止服务
echo   - 要停止服务，请关闭 "Streamlit 服务" 窗口
echo   - 如果界面显示旧内容，请先停止服务，
echo     然后在本目录运行：streamlit cache clear
echo ========================================
echo.

pause
