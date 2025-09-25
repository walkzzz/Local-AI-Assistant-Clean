#!/usr/bin/env python3
"""
Local AI Assistant 项目初始化脚本
功能：检查和配置项目环境、依赖、服务状态
"""

import os
import sys
import json
import subprocess
import requests
from pathlib import Path
from typing import Dict, List, Tuple

class ProjectInitializer:
    def __init__(self):
        self.project_root = Path(__file__).parent.parent
        self.env_file = self.project_root / ".env"
        self.env_example = self.project_root / ".env.example"
        self.requirements_file = self.project_root / "requirements.txt"
        
    def check_python_version(self) -> bool:
        """检查 Python 版本"""
        version = sys.version_info
        if version.major < 3 or (version.major == 3 and version.minor < 9):
            print(f"❌ Python 版本过低: {version.major}.{version.minor}")
            print("   需要 Python 3.9 或更高版本")
            return False
        
        print(f"✅ Python 版本: {version.major}.{version.minor}.{version.micro}")
        return True
    
    def check_dependencies(self) -> bool:
        """检查 Python 依赖包"""
        print("\n📦 检查 Python 依赖...")
        
        if not self.requirements_file.exists():
            print("❌ requirements.txt 文件不存在")
            return False
        
        try:
            # 尝试导入关键依赖
            import langchain
            import langgraph
            import requests
            import pydantic
            print("✅ 核心依赖包已安装")
            return True
        except ImportError as e:
            print(f"❌ 缺少依赖包: {e}")
            print("   请运行: pip install -r requirements.txt")
            return False
    
    def setup_env_file(self) -> bool:
        """设置环境变量文件"""
        print("\n🔧 配置环境变量...")
        
        if not self.env_file.exists():
            if self.env_example.exists():
                # 复制示例文件
                with open(self.env_example, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                with open(self.env_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                print("✅ 已创建 .env 文件（基于 .env.example）")
                print("⚠️  请编辑 .env 文件，填入您的 API 密钥")
                return True
            else:
                print("❌ .env.example 文件不存在，无法创建 .env")
                return False
        else:
            print("✅ .env 文件已存在")
            return True
    
    def check_ollama_service(self) -> bool:
        """检查 Ollama 服务状态"""
        print("\n🤖 检查 Ollama 服务...")
        
        try:
            response = requests.get("http://127.0.0.1:11434/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get("models", [])
                print(f"✅ Ollama 服务运行中，已安装 {len(models)} 个模型")
                
                # 检查是否有推荐模型
                model_names = [m.get("name", "") for m in models]
                if any("llama3" in name for name in model_names):
                    print("✅ 找到推荐的 Llama3 模型")
                else:
                    print("⚠️  建议安装 Llama3 模型: ollama pull llama3:8b")
                return True
            else:
                print("❌ Ollama 服务响应异常")
                return False
        except requests.exceptions.RequestException:
            print("❌ 无法连接到 Ollama 服务")
            print("   请确保 Ollama 已启动: ollama serve")
            return False
    
    def check_milvus_service(self) -> bool:
        """检查 Milvus 服务状态"""
        print("\n🔍 检查 Milvus 服务...")
        
        try:
            response = requests.get("http://127.0.0.1:19530/health", timeout=5)
            if response.status_code == 200:
                print("✅ Milvus 服务运行中")
                return True
            else:
                print("❌ Milvus 服务响应异常")
                return False
        except requests.exceptions.RequestException:
            print("⚠️  Milvus 服务未运行（可选）")
            print("   如需使用 RagDocs，请启动: docker run -p 19530:19530 milvusdb/milvus:latest")
            return False
    
    def check_nodejs_npm(self) -> bool:
        """检查 Node.js 和 npm"""
        print("\n🟢 检查 Node.js 环境...")
        
        try:
            # 检查 Node.js
            result = subprocess.run(["node", "--version"], 
                                  capture_output=True, text=True, timeout=10, shell=True)
            if result.returncode == 0:
                node_version = result.stdout.strip()
                print(f"✅ Node.js 版本: {node_version}")
            else:
                print("❌ Node.js 未安装")
                return False
            
            # 检查 npm
            result = subprocess.run(["npm", "--version"], 
                                  capture_output=True, text=True, timeout=10, shell=True)
            if result.returncode == 0:
                npm_version = result.stdout.strip()
                print(f"✅ npm 版本: {npm_version}")
                return True
            else:
                print("❌ npm 未安装")
                return False
                
        except subprocess.TimeoutExpired:
            print("❌ Node.js/npm 检查超时")
            return False
        except FileNotFoundError:
            print("❌ Node.js 未安装或不在 PATH 中")
            return False
        except Exception as e:
            print(f"❌ Node.js 检查出错: {e}")
            return False
    
    def check_mcp_packages(self) -> bool:
        """检查 MCP 包安装状态"""
        print("\n📦 检查 MCP 包...")
        
        # 根据项目配置文件定义的实际包名
        packages = [
            "@mcpservers/ragdocs",
            "@e2b/mcp-server", 
            "@modelcontextprotocol/sdk",
            "edge-tts-universal"
        ]
        
        installed_packages = []
        missing_packages = []
        
        for package in packages:
            try:
                result = subprocess.run(["npm", "list", "-g", package], 
                                      capture_output=True, text=True, timeout=10, shell=True)
                if result.returncode == 0:
                    installed_packages.append(package)
                else:
                    missing_packages.append(package)
            except (subprocess.TimeoutExpired, FileNotFoundError):
                missing_packages.append(package)
        
        if installed_packages:
            print(f"✅ 已安装的 MCP 包: {', '.join(installed_packages)}")
        
        if missing_packages:
            print(f"⚠️  未安装的 MCP 包: {', '.join(missing_packages)}")
            print("   推荐安装命令:")
            for package in missing_packages:
                print(f"   npm install -g {package}")
        
        # 检查 Python uv 工具（用于 uvx:// 前缀的服务）
        try:
            result = subprocess.run(["uv", "--version"], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print("✅ Python uv 工具已安装 (支持 uvx:// 服务)")
            else:
                print("⚠️  Python uv 工具未安装，部分 MCP 服务可能无法使用")
                print("   安装命令: python -m pip install uv")
        except (subprocess.TimeoutExpired, FileNotFoundError):
            print("⚠️  Python uv 工具未安装，部分 MCP 服务可能无法使用")
            print("   安装命令: python -m pip install uv")
        
        # 检查本地 Unreal MCP 插件
        self.check_local_unreal_plugin()
        
        return len(installed_packages) >= len(packages) // 2  # 至少安装一半的包
    
    def check_local_unreal_plugin(self) -> bool:
        """检查本地 Unreal MCP 插件配置"""
        print("\n🎮 检查 Unreal MCP 本地插件...")
        
        # 检查环境变量
        unreal_token = os.getenv("UNREAL_MCP_TOKEN")
        
        if not unreal_token:
            print("⚠️  UNREAL_MCP_TOKEN 未配置")
            print("   本地 Unreal MCP 插件使用指南:")
            print("   1. 从 GitHub 下载: kvick-gaming/unreal-mcp")
            print("   2. 在 Unreal Engine 中安装并启用插件")
            print("   3. 启动插件后，从 Output Log 中复制 Token")
            print("   4. Token 格式: UE-MCP-Server-Token: a9b3c2d4e5f6...")
            print("   5. 将完整 Token 填入 .env 文件中的 UNREAL_MCP_TOKEN")
            return False
        
        # 验证 Token 格式
        if unreal_token.startswith("UE-MCP-Server-Token:"):
            print("✅ UNREAL_MCP_TOKEN 配置格式正确")
            print(f"   Token 前缀: {unreal_token[:25]}...")
            return True
        elif unreal_token.startswith("your_") or len(unreal_token) < 10:
            print("⚠️  UNREAL_MCP_TOKEN 似乎是默认值，请更新为实际 Token")
            return False
        else:
            print("⚠️  UNREAL_MCP_TOKEN 格式可能不正确")
            print("   正确格式: UE-MCP-Server-Token: a9b3c2d4e5f6...")
            print("   当前值片段: " + unreal_token[:30] + "...")
            return False
    
    def validate_config_files(self) -> bool:
        """验证配置文件"""
        print("\n📋 验证配置文件...")
        
        config_files = [
            ("ai_resources/model_config.json", "模型配置"),
            ("ai_resources/tool_config/tool_list.json", "工具列表"),
            ("ai_resources/tool_config/mcp_config.json", "MCP 配置")
        ]
        
        all_valid = True
        for file_path, description in config_files:
            full_path = self.project_root / file_path
            if full_path.exists():
                try:
                    with open(full_path, 'r', encoding='utf-8') as f:
                        json.load(f)
                    print(f"✅ {description}: {file_path}")
                except json.JSONDecodeError as e:
                    print(f"❌ {description} JSON 格式错误: {e}")
                    all_valid = False
            else:
                print(f"❌ {description} 文件不存在: {file_path}")
                all_valid = False
        
        return all_valid
    
    def run_initialization(self):
        """运行完整的初始化检查"""
        print("🚀 Local AI Assistant 项目初始化检查")
        print("=" * 50)
        
        checks = [
            ("Python 版本", self.check_python_version),
            ("Python 依赖", self.check_dependencies),
            ("环境变量", self.setup_env_file),
            ("配置文件", self.validate_config_files),
            ("Ollama 服务", self.check_ollama_service),
            ("Milvus 服务", self.check_milvus_service),
            ("Node.js 环境", self.check_nodejs_npm),
            ("MCP 包", self.check_mcp_packages)
        ]
        
        results = []
        for name, check_func in checks:
            try:
                result = check_func()
                results.append((name, result))
            except Exception as e:
                print(f"❌ {name} 检查失败: {e}")
                results.append((name, False))
        
        # 总结结果
        print("\n" + "=" * 50)
        print("📊 初始化检查结果:")
        
        passed = sum(1 for _, result in results if result)
        total = len(results)
        
        for name, result in results:
            status = "✅" if result else "❌"
            print(f"{status} {name}")
        
        print(f"\n通过率: {passed}/{total} ({passed/total*100:.1f}%)")
        
        if passed == total:
            print("\n🎉 项目初始化完成，可以开始使用！")
            print("运行命令: python main.py")
        else:
            print("\n⚠️  请解决上述问题后重新运行初始化脚本")
        
        return passed == total

def main():
    """主函数"""
    initializer = ProjectInitializer()
    success = initializer.run_initialization()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()