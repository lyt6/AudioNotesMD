#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
环境检查脚本
用于验证 AudioNotes 项目运行所需的所有依赖和配置

运行方式:
    python scripts/check_environment.py
"""

import os
import sys
import subprocess
import importlib
from pathlib import Path


class Colors:
    """终端颜色"""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'
    BOLD = '\033[1m'


def print_header(text):
    """打印标题"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text:^60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}\n")


def print_success(text):
    """打印成功信息"""
    print(f"{Colors.GREEN}✓{Colors.END} {text}")


def print_error(text):
    """打印错误信息"""
    print(f"{Colors.RED}✗{Colors.END} {text}")


def print_warning(text):
    """打印警告信息"""
    print(f"{Colors.YELLOW}⚠{Colors.END} {text}")


def check_python_version():
    """检查 Python 版本"""
    print_header("检查 Python 环境")
    
    version = sys.version_info
    version_str = f"{version.major}.{version.minor}.{version.micro}"
    
    if version.major == 3 and version.minor >= 10:
        print_success(f"Python 版本: {version_str} (符合要求 >= 3.10)")
        return True
    else:
        print_error(f"Python 版本: {version_str} (需要 >= 3.10)")
        return False


def check_command(command, name, install_hint=""):
    """检查命令是否可用"""
    try:
        result = subprocess.run(
            [command, "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            # 获取版本号（通常在第一行）
            version = result.stdout.split('\n')[0] if result.stdout else result.stderr.split('\n')[0]
            print_success(f"{name}: {version}")
            return True
    except FileNotFoundError:
        print_error(f"{name}: 未安装")
        if install_hint:
            print(f"  {Colors.YELLOW}安装提示: {install_hint}{Colors.END}")
        return False
    except subprocess.TimeoutExpired:
        print_warning(f"{name}: 命令超时")
        return False
    except Exception as e:
        print_error(f"{name}: 检查失败 ({str(e)})")
        return False


def check_system_dependencies():
    """检查系统依赖"""
    print_header("检查系统依赖")
    
    results = []
    
    # 检查 ffmpeg
    if sys.platform == "win32":
        hint = "winget install ffmpeg"
    elif sys.platform == "darwin":
        hint = "brew install ffmpeg"
    else:
        hint = "sudo apt install ffmpeg"
    
    results.append(check_command("ffmpeg", "FFmpeg", hint))
    
    # 检查 PostgreSQL
    if sys.platform == "win32":
        pg_cmd = "psql"
        hint = "从 https://www.postgresql.org/download/ 下载安装"
    else:
        pg_cmd = "psql"
        hint = "sudo apt install postgresql" if sys.platform == "linux" else "brew install postgresql"
    
    results.append(check_command(pg_cmd, "PostgreSQL", hint))
    
    # 检查 Ollama
    results.append(check_command("ollama", "Ollama", "从 https://ollama.ai/ 下载安装"))
    
    return all(results)


def check_python_packages():
    """检查 Python 包"""
    print_header("检查 Python 依赖包")
    
    required_packages = [
        "chainlit",
        "loguru",
        "funasr",
        "modelscope",
        "torchaudio",
        "openai",
        "asyncpg",
        "sqlalchemy",
        "psycopg2",
        "dotenv"
    ]
    
    results = []
    for package in required_packages:
        try:
            # 特殊处理包名差异
            import_name = {
                "dotenv": "dotenv",
                "psycopg2": "psycopg2"
            }.get(package, package)
            
            mod = importlib.import_module(import_name)
            version = getattr(mod, "__version__", "未知版本")
            print_success(f"{package}: {version}")
            results.append(True)
        except ImportError:
            print_error(f"{package}: 未安装")
            results.append(False)
    
    if not all(results):
        print(f"\n{Colors.YELLOW}运行以下命令安装缺失的包:{Colors.END}")
        print(f"  pip install -r requirements.txt")
    
    return all(results)


def check_env_file():
    """检查环境配置文件"""
    print_header("检查环境配置")
    
    env_path = Path(".env")
    
    if not env_path.exists():
        print_error(".env 文件不存在")
        print(f"  {Colors.YELLOW}请复制 .env.example 并修改配置{Colors.END}")
        return False
    
    print_success(".env 文件存在")
    
    # 检查必需的环境变量
    required_vars = [
        "CHAINLIT_USERNAME",
        "CHAINLIT_PASSWORD",
        "CHAINLIT_AUTH_SECRET",
        "POSTGRES_USER",
        "POSTGRES_PASSWORD",
        "POSTGRES_DB",
        "POSTGRES_HOST",
        "OLLAMA_BASE_URL",
        "OLLAMA_MODEL"
    ]
    
    with open(env_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    missing_vars = []
    for var in required_vars:
        if var not in content or f"{var}=" not in content:
            missing_vars.append(var)
    
    if missing_vars:
        print_warning(f"缺少环境变量: {', '.join(missing_vars)}")
        return False
    
    print_success("所有必需的环境变量已配置")
    return True


def check_services():
    """检查服务状态"""
    print_header("检查服务状态")
    
    results = []
    
    # 检查 PostgreSQL
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        import psycopg2
        conn = psycopg2.connect(
            dbname="postgres",
            user=os.getenv("POSTGRES_USER", "username"),
            password=os.getenv("POSTGRES_PASSWORD", "password"),
            host=os.getenv("POSTGRES_HOST", "localhost"),
            port=os.getenv("POSTGRES_PORT", "5432")
        )
        conn.close()
        print_success("PostgreSQL 服务: 运行中")
        results.append(True)
    except Exception as e:
        print_error(f"PostgreSQL 服务: 连接失败 ({str(e)})")
        results.append(False)
    
    # 检查 Ollama
    try:
        import requests
        base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
        # 移除 /v1 后缀
        ollama_url = base_url.replace("/v1", "")
        response = requests.get(f"{ollama_url}/api/tags", timeout=5)
        if response.status_code == 200:
            print_success("Ollama 服务: 运行中")
            
            # 检查模型
            model = os.getenv("OLLAMA_MODEL", "qwen2:7b")
            models = response.json().get("models", [])
            model_names = [m["name"] for m in models]
            
            if model in model_names:
                print_success(f"模型 {model}: 已安装")
            else:
                print_warning(f"模型 {model}: 未安装")
                print(f"  {Colors.YELLOW}运行: ollama pull {model}{Colors.END}")
            
            results.append(True)
        else:
            print_error("Ollama 服务: 响应异常")
            results.append(False)
    except Exception as e:
        print_error(f"Ollama 服务: 连接失败 ({str(e)})")
        print(f"  {Colors.YELLOW}运行: ollama serve{Colors.END}")
        results.append(False)
    
    return all(results)


def check_directories():
    """检查必需的目录"""
    print_header("检查项目目录")
    
    required_dirs = [
        "app/services",
        "app/utils",
        "storage/logs",
        "storage/uploads"
    ]
    
    results = []
    for dir_path in required_dirs:
        path = Path(dir_path)
        if path.exists():
            print_success(f"{dir_path}: 存在")
            results.append(True)
        else:
            print_warning(f"{dir_path}: 不存在（将自动创建）")
            results.append(True)  # 目录会自动创建，不算错误
    
    return all(results)


def main():
    """主函数"""
    print(f"\n{Colors.BOLD}AudioNotes 环境检查工具{Colors.END}")
    print(f"{Colors.BLUE}检查项目运行所需的所有依赖和配置...{Colors.END}")
    
    checks = [
        ("Python 环境", check_python_version),
        ("系统依赖", check_system_dependencies),
        ("Python 包", check_python_packages),
        ("环境配置", check_env_file),
        ("项目目录", check_directories),
        ("服务状态", check_services),
    ]
    
    results = {}
    for name, check_func in checks:
        try:
            results[name] = check_func()
        except Exception as e:
            print_error(f"{name} 检查失败: {str(e)}")
            results[name] = False
    
    # 总结
    print_header("检查结果汇总")
    
    all_passed = True
    for name, passed in results.items():
        if passed:
            print_success(f"{name}: 通过")
        else:
            print_error(f"{name}: 失败")
            all_passed = False
    
    print("\n" + "="*60 + "\n")
    
    if all_passed:
        print(f"{Colors.GREEN}{Colors.BOLD}✓ 所有检查通过！可以运行项目。{Colors.END}")
        print(f"\n启动命令: {Colors.BLUE}chainlit run main.py{Colors.END}\n")
        return 0
    else:
        print(f"{Colors.RED}{Colors.BOLD}✗ 部分检查失败，请修复后再运行。{Colors.END}")
        print(f"\n详细文档: {Colors.BLUE}docs/TROUBLESHOOTING.md{Colors.END}\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())
