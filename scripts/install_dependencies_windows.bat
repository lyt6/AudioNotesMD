@echo off
REM AudioNotes Windows 快速安装脚本
REM 用途：一键安装所有系统依赖

echo ====================================
echo AudioNotes 系统依赖安装脚本
echo ====================================
echo.

REM 检查是否有管理员权限
net session >nul 2>&1
if %errorLevel% == 0 (
    echo [OK] 以管理员身份运行
) else (
    echo [错误] 请以管理员身份运行此脚本！
    echo 右键点击脚本，选择"以管理员身份运行"
    pause
    exit /b 1
)

echo.
echo 正在检查 winget 是否可用...
winget --version >nul 2>&1
if %errorLevel% neq 0 (
    echo [错误] winget 不可用
    echo 请确保 Windows 版本为 Windows 10 1809+ 或 Windows 11
    echo 或手动安装 App Installer: https://www.microsoft.com/store/productId/9NBLGGH4NNS1
    pause
    exit /b 1
)
echo [OK] winget 已安装

echo.
echo ====================================
echo 1. 安装 FFmpeg
echo ====================================
winget list --id Gyan.FFmpeg >nul 2>&1
if %errorLevel% == 0 (
    echo [跳过] FFmpeg 已安装
) else (
    echo 正在安装 FFmpeg...
    winget install -e --id Gyan.FFmpeg --silent --accept-package-agreements --accept-source-agreements
    if %errorLevel% == 0 (
        echo [OK] FFmpeg 安装成功
    ) else (
        echo [错误] FFmpeg 安装失败
    )
)

echo.
echo ====================================
echo 2. 安装 PostgreSQL
echo ====================================
winget list --id PostgreSQL.PostgreSQL >nul 2>&1
if %errorLevel% == 0 (
    echo [跳过] PostgreSQL 已安装
) else (
    echo 正在安装 PostgreSQL 13...
    echo 注意：安装过程中需要设置数据库密码
    winget install -e --id PostgreSQL.PostgreSQL.13
    if %errorLevel% == 0 (
        echo [OK] PostgreSQL 安装成功
    ) else (
        echo [错误] PostgreSQL 安装失败
    )
)

echo.
echo ====================================
echo 3. 安装 Ollama
echo ====================================
winget list --id Ollama.Ollama >nul 2>&1
if %errorLevel% == 0 (
    echo [跳过] Ollama 已安装
) else (
    echo 正在安装 Ollama...
    winget install -e --id Ollama.Ollama --silent --accept-package-agreements --accept-source-agreements
    if %errorLevel% == 0 (
        echo [OK] Ollama 安装成功
    ) else (
        echo [错误] Ollama 安装失败
    )
)

echo.
echo ====================================
echo 4. 安装 Python
echo ====================================
python --version >nul 2>&1
if %errorLevel% == 0 (
    for /f "tokens=2" %%i in ('python --version') do set PYTHON_VERSION=%%i
    echo [OK] Python 已安装: %PYTHON_VERSION%
) else (
    echo 正在安装 Python 3.10...
    winget install -e --id Python.Python.3.10 --silent --accept-package-agreements --accept-source-agreements
    if %errorLevel% == 0 (
        echo [OK] Python 安装成功
    ) else (
        echo [错误] Python 安装失败
    )
)

echo.
echo ====================================
echo 安装完成！
echo ====================================
echo.
echo 后续步骤：
echo 1. 重启命令提示符（使环境变量生效）
echo 2. 拉取 Ollama 模型：ollama pull qwen2:7b
echo 3. 运行环境检查：python scripts/check_environment.py
echo.
echo 详细文档：docs/TROUBLESHOOTING.md
echo.
pause
