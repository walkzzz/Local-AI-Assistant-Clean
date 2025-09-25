#!/usr/bin/env python3
"""
Local AI Assistant 配置管理脚本
功能：验证、更新、备份配置文件
"""

import os
import sys
import json
import shutil
import time
from pathlib import Path
from typing import Dict, List, Optional, Any

class ConfigManager:
    def __init__(self):
        self.project_root = Path(__file__).parent.parent
        self.config_files = {
            "model": self.project_root / "ai_resources" / "model_config.json",
            "tools": self.project_root / "ai_resources" / "tool_config" / "tool_list.json",
            "mcp": self.project_root / "ai_resources" / "tool_config" / "mcp_config.json",
            "env": self.project_root / ".env",
            "env_example": self.project_root / ".env.example"
        }
        self.backup_dir = self.project_root / "config_backups"
        self.backup_dir.mkdir(exist_ok=True)
    
    def validate_json_file(self, file_path: Path) -> tuple[bool, Optional[str]]:
        """验证 JSON 文件格式"""
        if not file_path.exists():
            return False, f"文件不存在: {file_path}"
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                json.load(f)
            return True, None
        except json.JSONDecodeError as e:
            return False, f"JSON 格式错误: {e}"
        except Exception as e:
            return False, f"读取文件失败: {e}"
    
    def validate_model_config(self) -> tuple[bool, List[str]]:
        """验证模型配置"""
        config_file = self.config_files["model"]
        messages = []
        
        valid, error = self.validate_json_file(config_file)
        if not valid:
            return False, [error or "未知错误"]
        
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            # 检查必需字段
            required_fields = ["model_name", "temperature", "max_tokens"]
            for field in required_fields:
                if field not in config:
                    messages.append(f"缺少必需字段: {field}")
            
            # 检查数值范围
            if "temperature" in config:
                temp = config["temperature"]
                if not isinstance(temp, (int, float)) or not 0 <= temp <= 2:
                    messages.append("temperature 应该在 0-2 之间")
            
            if "max_tokens" in config:
                tokens = config["max_tokens"]
                if not isinstance(tokens, int) or tokens <= 0:
                    messages.append("max_tokens 应该是正整数")
            
            return len(messages) == 0, messages
            
        except Exception as e:
            return False, [f"验证模型配置失败: {e}"]
    
    def validate_tools_config(self) -> tuple[bool, List[str]]:
        """验证工具配置"""
        config_file = self.config_files["tools"]
        messages = []
        
        valid, error = self.validate_json_file(config_file)
        if not valid:
            return False, [error or "未知错误"]
        
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                tools = json.load(f)
            
            if not isinstance(tools, list):
                return False, ["工具配置应该是数组格式"]
            
            required_fields = ["tool_name", "description", "trigger_keywords"]
            for i, tool in enumerate(tools):
                for field in required_fields:
                    if field not in tool:
                        messages.append(f"工具 {i}: 缺少字段 {field}")
                
                if "trigger_keywords" in tool and not isinstance(tool["trigger_keywords"], list):
                    messages.append(f"工具 {i}: trigger_keywords 应该是数组")
            
            return len(messages) == 0, messages
            
        except Exception as e:
            return False, [f"验证工具配置失败: {e}"]
    
    def validate_mcp_config(self) -> tuple[bool, List[str]]:
        """验证 MCP 配置"""
        config_file = self.config_files["mcp"]
        messages = []
        
        valid, error = self.validate_json_file(config_file)
        if not valid:
            return False, [error or "未知错误"]
        
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                mcp_config = json.load(f)
            
            if not isinstance(mcp_config, dict):
                return False, ["MCP 配置应该是对象格式"]
            
            for service_name, service_config in mcp_config.items():
                if "mcp_config" not in service_config:
                    messages.append(f"服务 {service_name}: 缺少 mcp_config")
                    continue
                
                mcp_section = service_config["mcp_config"]
                required_fields = ["endpoint", "method", "request_params"]
                
                for field in required_fields:
                    if field not in mcp_section:
                        messages.append(f"服务 {service_name}: 缺少字段 {field}")
            
            return len(messages) == 0, messages
            
        except Exception as e:
            return False, [f"验证 MCP 配置失败: {e}"]
    
    def validate_env_file(self) -> tuple[bool, List[str]]:
        """验证环境变量文件"""
        env_file = self.config_files["env"]
        messages = []
        
        if not env_file.exists():
            messages.append(".env 文件不存在")
            return False, messages
        
        try:
            with open(env_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            # 检查关键环境变量
            important_vars = [
                "MOTA_TEXTGEN_TOKEN",
                "MOTA_TRANSLATE_TOKEN", 
                "MOTA_IMAGEGEN_TOKEN",
                "DASHSCOPE_API_KEY",
                "DOUBAO_API_KEY"
            ]
            
            env_vars = {}
            for line in lines:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    env_vars[key.strip()] = value.strip()
            
            for var in important_vars:
                if var not in env_vars:
                    messages.append(f"缺少环境变量: {var}")
                elif not env_vars[var] or env_vars[var].startswith('your_'):
                    messages.append(f"环境变量未配置: {var}")
            
            return len(messages) == 0, messages
            
        except Exception as e:
            return False, [f"验证环境变量失败: {e}"]
    
    def backup_configs(self) -> Path:
        """备份所有配置文件"""
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        backup_subdir = self.backup_dir / f"backup_{timestamp}"
        backup_subdir.mkdir(exist_ok=True)
        
        print(f"📦 备份配置文件到: {backup_subdir}")
        
        backed_up = []
        for config_name, config_path in self.config_files.items():
            if config_path.exists():
                backup_path = backup_subdir / f"{config_name}_{config_path.name}"
                shutil.copy2(config_path, backup_path)
                backed_up.append(config_name)
                print(f"✅ 已备份: {config_name}")
            else:
                print(f"⚠️  跳过不存在的文件: {config_name}")
        
        # 创建备份信息文件
        backup_info = {
            "timestamp": timestamp,
            "backed_up_files": backed_up,
            "source_files": {name: str(path) for name, path in self.config_files.items()},
            "backup_dir": str(backup_subdir)
        }
        
        info_file = backup_subdir / "backup_info.json"
        with open(info_file, 'w', encoding='utf-8') as f:
            json.dump(backup_info, f, indent=2, ensure_ascii=False)
        
        print(f"📋 备份信息: {info_file}")
        return backup_subdir
    
    def restore_configs(self, backup_dir: str) -> bool:
        """从备份恢复配置文件"""
        backup_path = Path(backup_dir)
        if not backup_path.exists():
            print(f"❌ 备份目录不存在: {backup_path}")
            return False
        
        info_file = backup_path / "backup_info.json"
        if not info_file.exists():
            print(f"❌ 备份信息文件不存在: {info_file}")
            return False
        
        try:
            with open(info_file, 'r', encoding='utf-8') as f:
                backup_info = json.load(f)
            
            print(f"📦 从备份恢复配置: {backup_info['timestamp']}")
            
            restored = []
            for config_name in backup_info['backed_up_files']:
                if config_name in self.config_files:
                    source_file = list(backup_path.glob(f"{config_name}_*"))
                    if source_file:
                        target_path = self.config_files[config_name]
                        target_path.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(source_file[0], target_path)
                        restored.append(config_name)
                        print(f"✅ 已恢复: {config_name}")
                    else:
                        print(f"⚠️  备份文件不存在: {config_name}")
            
            print(f"📋 恢复完成，共恢复 {len(restored)} 个文件")
            return len(restored) > 0
            
        except Exception as e:
            print(f"❌ 恢复配置失败: {e}")
            return False
    
    def update_model_config(self, updates: Dict[str, Any]) -> bool:
        """更新模型配置"""
        config_file = self.config_files["model"]
        
        try:
            # 读取现有配置
            if config_file.exists():
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
            else:
                config = {}
            
            # 应用更新
            config.update(updates)
            
            # 写回文件
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            print(f"✅ 模型配置已更新: {updates}")
            return True
            
        except Exception as e:
            print(f"❌ 更新模型配置失败: {e}")
            return False
    
    def list_backups(self) -> List[Path]:
        """列出所有备份"""
        if not self.backup_dir.exists():
            return []
        
        backups = [d for d in self.backup_dir.iterdir() if d.is_dir() and d.name.startswith("backup_")]
        backups.sort(key=lambda x: x.name, reverse=True)
        
        print(f"📦 找到 {len(backups)} 个备份:")
        for backup in backups:
            info_file = backup / "backup_info.json"
            if info_file.exists():
                try:
                    with open(info_file, 'r', encoding='utf-8') as f:
                        info = json.load(f)
                    timestamp = info.get("timestamp", "未知时间")
                    file_count = len(info.get("backed_up_files", []))
                    print(f"  • {backup.name}: {timestamp} ({file_count} 个文件)")
                except:
                    print(f"  • {backup.name}: 信息读取失败")
            else:
                print(f"  • {backup.name}: 无信息文件")
        
        return backups
    
    def validate_all_configs(self) -> bool:
        """验证所有配置文件"""
        print("🔍 验证配置文件...")
        
        validations = [
            ("模型配置", self.validate_model_config),
            ("工具配置", self.validate_tools_config),
            ("MCP 配置", self.validate_mcp_config),
            ("环境变量", self.validate_env_file)
        ]
        
        all_valid = True
        for name, validator in validations:
            try:
                valid, messages = validator()
                if valid:
                    print(f"✅ {name}: 验证通过")
                else:
                    print(f"❌ {name}: 验证失败")
                    for msg in messages:
                        print(f"   • {msg}")
                    all_valid = False
            except Exception as e:
                print(f"💥 {name}: 验证异常 - {e}")
                all_valid = False
        
        return all_valid

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Local AI Assistant 配置管理器")
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # 验证命令
    validate_parser = subparsers.add_parser('validate', help='验证配置文件')
    
    # 备份命令
    backup_parser = subparsers.add_parser('backup', help='备份配置文件')
    
    # 恢复命令
    restore_parser = subparsers.add_parser('restore', help='恢复配置文件')
    restore_parser.add_argument('backup_dir', help='备份目录路径')
    
    # 列出备份命令
    list_parser = subparsers.add_parser('list', help='列出所有备份')
    
    # 更新命令
    update_parser = subparsers.add_parser('update', help='更新模型配置')
    update_parser.add_argument('--model', help='模型名称')
    update_parser.add_argument('--temperature', type=float, help='温度参数')
    update_parser.add_argument('--max-tokens', type=int, help='最大 token 数')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    manager = ConfigManager()
    
    if args.command == 'validate':
        success = manager.validate_all_configs()
        sys.exit(0 if success else 1)
    
    elif args.command == 'backup':
        backup_dir = manager.backup_configs()
        print(f"✅ 备份完成: {backup_dir}")
    
    elif args.command == 'restore':
        success = manager.restore_configs(args.backup_dir)
        sys.exit(0 if success else 1)
    
    elif args.command == 'list':
        manager.list_backups()
    
    elif args.command == 'update':
        updates = {}
        if args.model:
            updates['model_name'] = args.model
        if args.temperature is not None:
            updates['temperature'] = args.temperature
        if args.max_tokens:
            updates['max_tokens'] = args.max_tokens
        
        if updates:
            success = manager.update_model_config(updates)
            sys.exit(0 if success else 1)
        else:
            print("❌ 没有指定要更新的参数")
            sys.exit(1)

if __name__ == "__main__":
    main()