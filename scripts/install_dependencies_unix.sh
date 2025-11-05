#!/bin/bash
# AudioNotes macOS/Linux 快速安装脚本
# 用途：一键安装所有系统依赖

set -e

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "===================================="
echo "AudioNotes 系统依赖安装脚本"
echo "===================================="
echo ""

# 检测操作系统
if [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macos"
    echo "检测到操作系统: macOS"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="linux"
    echo "检测到操作系统: Linux"
else
    echo -e "${RED}[错误]${NC} 不支持的操作系统: $OSTYPE"
    exit 1
fi

echo ""

# 安装 FFmpeg
echo "===================================="
echo "1. 安装 FFmpeg"
echo "===================================="

if command -v ffmpeg &> /dev/null; then
    echo -e "${GREEN}[跳过]${NC} FFmpeg 已安装: $(ffmpeg -version | head -n 1)"
else
    if [ "$OS" == "macos" ]; then
        if command -v brew &> /dev/null; then
            echo "正在通过 Homebrew 安装 FFmpeg..."
            brew install ffmpeg
            echo -e "${GREEN}[OK]${NC} FFmpeg 安装成功"
        else
            echo -e "${RED}[错误]${NC} 请先安装 Homebrew: https://brew.sh/"
            exit 1
        fi
    else
        echo "正在通过 apt 安装 FFmpeg..."
        sudo apt update
        sudo apt install -y ffmpeg
        echo -e "${GREEN}[OK]${NC} FFmpeg 安装成功"
    fi
fi

echo ""

# 安装 PostgreSQL
echo "===================================="
echo "2. 安装 PostgreSQL"
echo "===================================="

if command -v psql &> /dev/null; then
    echo -e "${GREEN}[跳过]${NC} PostgreSQL 已安装: $(psql --version)"
else
    if [ "$OS" == "macos" ]; then
        echo "正在通过 Homebrew 安装 PostgreSQL..."
        brew install postgresql@13
        brew services start postgresql@13
        echo -e "${GREEN}[OK]${NC} PostgreSQL 安装成功"
    else
        echo "正在通过 apt 安装 PostgreSQL..."
        sudo apt install -y postgresql postgresql-contrib
        sudo systemctl start postgresql
        sudo systemctl enable postgresql
        echo -e "${GREEN}[OK]${NC} PostgreSQL 安装成功"
        echo -e "${YELLOW}[提示]${NC} 请设置数据库密码："
        echo "  sudo -u postgres psql -c \"ALTER USER postgres PASSWORD 'your-password';\""
    fi
fi

echo ""

# 安装 Ollama
echo "===================================="
echo "3. 安装 Ollama"
echo "===================================="

if command -v ollama &> /dev/null; then
    echo -e "${GREEN}[跳过]${NC} Ollama 已安装: $(ollama --version)"
else
    echo "正在安装 Ollama..."
    curl -fsSL https://ollama.ai/install.sh | sh
    echo -e "${GREEN}[OK]${NC} Ollama 安装成功"
fi

echo ""

# 检查 Python
echo "===================================="
echo "4. 检查 Python"
echo "===================================="

if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
    PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d'.' -f1)
    PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d'.' -f2)
    
    if [ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -ge 10 ]; then
        echo -e "${GREEN}[OK]${NC} Python 版本符合要求: $PYTHON_VERSION"
    else
        echo -e "${RED}[错误]${NC} Python 版本过低: $PYTHON_VERSION (需要 3.10+)"
        echo "请手动安装 Python 3.10+"
        exit 1
    fi
else
    echo -e "${RED}[错误]${NC} 未检测到 Python"
    echo "请手动安装 Python 3.10+"
    exit 1
fi

echo ""
echo "===================================="
echo "安装完成！"
echo "===================================="
echo ""
echo "后续步骤："
echo "1. 拉取 Ollama 模型：ollama pull qwen2:7b"
echo "2. 运行环境检查：python3 scripts/check_environment.py"
echo ""
echo "详细文档：docs/TROUBLESHOOTING.md"
echo ""
