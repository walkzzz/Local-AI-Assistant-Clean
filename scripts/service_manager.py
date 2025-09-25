#!/usr/bin/env python3
"""
Local AI Assistant 服务管理脚本
功能：启动、停止、监控依赖服务（Ollama、Milvus等）
"""

import os
import sys
import time
import subprocess
import signal
import requests
import json
from pathlib import Path
from typing import Dict, List, Optional

class ServiceManager:
    def __init__(self):
        self.project_root = Path(__file__).parent.parent
        self.services = {
            "ollama": {
                "name": "Ollama",
                "check_url": "http://127.0.0.1:11434/api/tags",
                "start_cmd": ["ollama", "serve"],
                "port": 11434,
                "required": True
            },
            "milvus": {
                "name": "Milvus",
                "check_url": "http://127.0.0.1:19530",
                "docker_cmd": ["docker", "run", "-d", "--name", "milvus-standalone", 
                              "-p", "19530:19530", "-p", "9091:9091", 
                              "-v", "milvus_data:/var/lib/milvus",
                              "milvusdb/milvus:v2.3.8", "milvus", "run", "standalone"],
                "port": 19530,
                "required": False
            }
        }
        self.process_file = self.project_root / ".service_pids"
    
    def check_service_status(self, service_name: str) -> bool:
        """检查服务状态"""
        if service_name not in self.services:
            return False
        
        service = self.services[service_name]
        try:
            response = requests.get(service["check_url"], timeout=5)
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False
    
    def check_port(self, port: int) -> bool:
        """检查端口是否被占用"""
        import socket
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(1)
                result = s.connect_ex(('127.0.0.1', port))
                return result == 0
        except:
            return False
    
    def start_ollama(self) -> bool:
        """启动 Ollama 服务"""
        print("🤖 启动 Ollama 服务...")
        
        if self.check_service_status("ollama"):
            print("✅ Ollama 服务已在运行")
            return True
        
        try:
            # 检查 ollama 命令是否可用
            subprocess.run(["ollama", "--version"], 
                         check=True, capture_output=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("❌ Ollama 未安装或不在 PATH 中")
            print("   请从 https://ollama.ai/ 下载并安装 Ollama")
            return False
        
        try:
            # 启动 Ollama 服务
            process = subprocess.Popen(
                ["ollama", "serve"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            
            # 保存进程 PID
            self.save_process_pid("ollama", process.pid)
            
            # 等待服务启动
            print("⌛ 等待 Ollama 服务启动...")
            for i in range(30):  # 最多等待30秒
                if self.check_service_status("ollama"):
                    print("✅ Ollama 服务启动成功")
                    return True
                time.sleep(1)
            
            print("❌ Ollama 服务启动超时")
            return False
            
        except Exception as e:
            print(f"❌ 启动 Ollama 失败: {e}")
            return False
    
    def start_milvus(self) -> bool:
        """启动 Milvus 服务"""
        print("🔍 启动 Milvus 服务...")
        
        if self.check_service_status("milvus"):
            print("✅ Milvus 服务已在运行")
            return True
        
        try:
            # 检查 Docker 和 docker-compose 是否可用
            subprocess.run(["docker", "--version"], 
                         check=True, capture_output=True)
            subprocess.run(["docker-compose", "--version"], 
                         check=True, capture_output=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("❌ Docker 或 docker-compose 未安装")
            print("   请安装 Docker Desktop 以运行 Milvus")
            return False
        
        try:
            # 使用 docker-compose 启动 Milvus
            compose_file = self.project_root / "docker-compose-milvus.yml"
            if not compose_file.exists():
                print("❌ docker-compose-milvus.yml 文件不存在")
                return False
            
            print("🚀 使用 docker-compose 启动 Milvus...")
            result = subprocess.run([
                "docker-compose", "-f", str(compose_file), "up", "-d"
            ], capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"❌ 启动 Milvus 失败: {result.stderr}")
                return False
            
            # 等待服务启动
            print("⌛ 等待 Milvus 服务启动（首次启动可能需要几分钟）...")
            for i in range(180):  # 等待3分钟
                if self.check_service_status("milvus"):
                    print("✅ Milvus 服务启动成功")
                    return True
                if i % 10 == 0:  # 每10秒显示一次进度
                    print(f"   等待中... ({i//10 + 1}/18)")
                time.sleep(1)
            
            print("❌ Milvus 服务启动超时")
            print("   请检查 docker-compose 日志: docker-compose -f docker-compose-milvus.yml logs")
            return False
            
        except subprocess.CalledProcessError as e:
            print(f"❌ 启动 Milvus 失败: {e}")
            return False
    
    def stop_ollama(self) -> bool:
        """停止 Ollama 服务"""
        print("🛑 停止 Ollama 服务...")
        
        pid = self.get_process_pid("ollama")
        if pid:
            try:
                os.kill(pid, signal.SIGTERM)
                time.sleep(2)
                
                # 检查是否已停止
                try:
                    os.kill(pid, 0)  # 检查进程是否存在
                    print("🔄 强制终止 Ollama 进程...")
                    # Windows 下使用 SIGTERM，非 Windows 使用 SIGKILL
                    import platform
                    if platform.system() == "Windows":
                        os.kill(pid, signal.SIGTERM)
                    else:
                        # 在非 Windows 系统上使用 9 （SIGKILL）
                        os.kill(pid, 9)
                except ProcessLookupError:
                    pass  # 进程已不存在
                
                self.remove_process_pid("ollama")
                print("✅ Ollama 服务已停止")
                return True
                
            except ProcessLookupError:
                print("⚠️  Ollama 进程已不存在")
                self.remove_process_pid("ollama")
                return True
            except Exception as e:
                print(f"❌ 停止 Ollama 失败: {e}")
                return False
        else:
            print("⚠️  未找到 Ollama 进程 PID")
            return True
    
    def stop_milvus(self) -> bool:
        """停止 Milvus 服务"""
        print("🛑 停止 Milvus 服务...")
        
        try:
            # 使用 docker-compose 停止
            compose_file = self.project_root / "docker-compose-milvus.yml"
            if compose_file.exists():
                result = subprocess.run([
                    "docker-compose", "-f", str(compose_file), "down"
                ], capture_output=True, text=True)
                
                if result.returncode == 0:
                    print("✅ Milvus 服务已停止")
                    return True
            
            # 如果 docker-compose 方式失败，尝试直接停止容器
            containers = ["milvus-standalone", "milvus-etcd", "milvus-minio"]
            for container in containers:
                subprocess.run(["docker", "stop", container], 
                             capture_output=True)
                subprocess.run(["docker", "rm", container], 
                             capture_output=True)
            
            print("✅ Milvus 服务已停止")
            return True
                
        except subprocess.CalledProcessError as e:
            print(f"❌ 停止 Milvus 失败: {e}")
            return False
    
    def save_process_pid(self, service_name: str, pid: int):
        """保存进程 PID"""
        pids = {}
        if self.process_file.exists():
            try:
                with open(self.process_file, 'r') as f:
                    pids = json.load(f)
            except:
                pass
        
        pids[service_name] = pid
        
        with open(self.process_file, 'w') as f:
            json.dump(pids, f)
    
    def get_process_pid(self, service_name: str) -> Optional[int]:
        """获取进程 PID"""
        if not self.process_file.exists():
            return None
        
        try:
            with open(self.process_file, 'r') as f:
                pids = json.load(f)
            return pids.get(service_name)
        except:
            return None
    
    def remove_process_pid(self, service_name: str):
        """移除进程 PID"""
        if not self.process_file.exists():
            return
        
        try:
            with open(self.process_file, 'r') as f:
                pids = json.load(f)
            
            if service_name in pids:
                del pids[service_name]
            
            with open(self.process_file, 'w') as f:
                json.dump(pids, f)
        except:
            pass
    
    def check_all_services(self):
        """检查所有服务状态"""
        print("🔍 检查服务状态...")
        print("=" * 40)
        
        for service_name, service in self.services.items():
            status = "🟢 运行中" if self.check_service_status(service_name) else "🔴 未运行"
            required = "必需" if service["required"] else "可选"
            port_status = "✅ 端口开放" if self.check_port(service["port"]) else "❌ 端口关闭"
            
            print(f"{service['name']} ({required}): {status} | {port_status}")
    
    def start_all_services(self):
        """启动所有服务"""
        print("🚀 启动所有服务...")
        print("=" * 40)
        
        success_count = 0
        total_count = 0
        
        # 启动必需服务
        for service_name, service in self.services.items():
            if service["required"]:
                total_count += 1
                if service_name == "ollama":
                    if self.start_ollama():
                        success_count += 1
        
        # 启动可选服务
        for service_name, service in self.services.items():
            if not service["required"]:
                print(f"\n🤔 是否启动 {service['name']} (可选服务)? (y/N): ", end="")
                response = input().strip().lower()
                if response in ['y', 'yes']:
                    total_count += 1
                    if service_name == "milvus":
                        if self.start_milvus():
                            success_count += 1
        
        print(f"\n📊 服务启动结果: {success_count}/{total_count}")
        return success_count == total_count
    
    def stop_all_services(self):
        """停止所有服务"""
        print("🛑 停止所有服务...")
        print("=" * 40)
        
        # 停止所有已知服务
        for service_name in self.services.keys():
            if service_name == "ollama":
                self.stop_ollama()
            elif service_name == "milvus":
                self.stop_milvus()
        
        # 清理 PID 文件
        if self.process_file.exists():
            self.process_file.unlink()
        
        print("✅ 所有服务已停止")
    
    def install_ollama_models(self):
        """安装推荐的 Ollama 模型"""
        print("📦 安装 Ollama 模型...")
        
        if not self.check_service_status("ollama"):
            print("❌ Ollama 服务未运行，请先启动服务")
            return False
        
        recommended_models = [
            "llama3:8b",
            "qwen:7b",
            "nomic-embed-text"  # 用于嵌入
        ]
        
        for model in recommended_models:
            print(f"📥 安装模型: {model}")
            try:
                result = subprocess.run(
                    ["ollama", "pull", model],
                    timeout=600  # 10分钟超时
                )
                if result.returncode == 0:
                    print(f"✅ {model} 安装成功")
                else:
                    print(f"❌ {model} 安装失败")
            except subprocess.TimeoutExpired:
                print(f"⏰ {model} 安装超时")
            except Exception as e:
                print(f"💥 {model} 安装异常: {e}")

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Local AI Assistant 服务管理器")
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # 状态检查命令
    status_parser = subparsers.add_parser('status', help='检查服务状态')
    
    # 启动命令
    start_parser = subparsers.add_parser('start', help='启动服务')
    start_parser.add_argument('service', nargs='?', choices=['ollama', 'milvus', 'all'], 
                             default='all', help='要启动的服务')
    
    # 停止命令
    stop_parser = subparsers.add_parser('stop', help='停止服务')
    stop_parser.add_argument('service', nargs='?', choices=['ollama', 'milvus', 'all'], 
                            default='all', help='要停止的服务')
    
    # 重启命令
    restart_parser = subparsers.add_parser('restart', help='重启服务')
    restart_parser.add_argument('service', nargs='?', choices=['ollama', 'milvus', 'all'], 
                               default='all', help='要重启的服务')
    
    # 安装模型命令
    install_parser = subparsers.add_parser('install', help='安装 Ollama 模型')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    manager = ServiceManager()
    
    if args.command == 'status':
        manager.check_all_services()
    
    elif args.command == 'start':
        if args.service == 'all':
            success = manager.start_all_services()
            sys.exit(0 if success else 1)
        elif args.service == 'ollama':
            success = manager.start_ollama()
            sys.exit(0 if success else 1)
        elif args.service == 'milvus':
            success = manager.start_milvus()
            sys.exit(0 if success else 1)
    
    elif args.command == 'stop':
        if args.service == 'all':
            manager.stop_all_services()
        elif args.service == 'ollama':
            success = manager.stop_ollama()
            sys.exit(0 if success else 1)
        elif args.service == 'milvus':
            success = manager.stop_milvus()
            sys.exit(0 if success else 1)
    
    elif args.command == 'restart':
        # 先停止再启动
        if args.service == 'all':
            manager.stop_all_services()
            success = manager.start_all_services()
            sys.exit(0 if success else 1)
        elif args.service == 'ollama':
            manager.stop_ollama()
            success = manager.start_ollama()
            sys.exit(0 if success else 1)
        elif args.service == 'milvus':
            manager.stop_milvus()
            success = manager.start_milvus()
            sys.exit(0 if success else 1)
    
    elif args.command == 'install':
        manager.install_ollama_models()

if __name__ == "__main__":
    main()