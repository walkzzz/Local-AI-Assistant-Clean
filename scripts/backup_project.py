#!/usr/bin/env python3
"""
Local AI Assistant 项目备份脚本
功能：完整备份项目文件、配置、数据库
"""

import os
import sys
import shutil
import tarfile
import zipfile
import json
import time
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional

class ProjectBackup:
    def __init__(self):
        self.project_root = Path(__file__).parent.parent
        self.backup_root = self.project_root.parent / "Local-AI-Assistant-Backups"
        self.backup_root.mkdir(exist_ok=True)
        
        # 需要备份的目录和文件
        self.backup_items = {
            "core": {
                "path": "core/",
                "description": "核心代码模块",
                "required": True
            },
            "ai_resources": {
                "path": "ai_resources/",
                "description": "AI 资源配置",
                "required": True
            },
            "docs": {
                "path": "docs/",
                "description": "项目文档",
                "required": False
            },
            "scripts": {
                "path": "scripts/",
                "description": "工具脚本",
                "required": False
            },
            "tests": {
                "path": "tests/",
                "description": "测试文件",
                "required": False
            },
            "config_files": {
                "path": [".env", ".env.example", "requirements.txt", "main.py", 
                        "README.md", "CHANGELOG.md", ".gitignore"],
                "description": "配置文件",
                "required": True
            },
            "logs": {
                "path": "logs/",
                "description": "日志文件",
                "required": False
            },
            "data": {
                "path": ["chroma_db/", "conversation_memory.json", ".service_pids"],
                "description": "运行时数据",
                "required": False
            }
        }
        
        # 排除的文件和目录
        self.exclude_patterns = [
            "__pycache__",
            "*.pyc",
            "*.pyo",
            "*.pyd",
            ".pytest_cache",
            "test_reports",
            "log_reports",
            "config_backups",
            ".git",
            "venv",
            "env",
            ".venv",
            "node_modules"
        ]
    
    def get_backup_info(self) -> Dict:
        """获取备份信息"""
        return {
            "timestamp": datetime.now().isoformat(),
            "project_root": str(self.project_root),
            "backup_items": self.backup_items,
            "exclude_patterns": self.exclude_patterns,
            "python_version": sys.version,
            "platform": sys.platform
        }
    
    def check_backup_items(self) -> Dict[str, bool]:
        """检查备份项目的存在状态"""
        print("🔍 检查备份项目...")
        
        status = {}
        for item_name, item_config in self.backup_items.items():
            paths = item_config["path"]
            if isinstance(paths, str):
                paths = [paths]
            
            exists = False
            for path in paths:
                full_path = self.project_root / path
                if full_path.exists():
                    exists = True
                    break
            
            status[item_name] = exists
            required = "必需" if item_config["required"] else "可选"
            status_icon = "✅" if exists else "❌"
            print(f"   {status_icon} {item_config['description']} ({required})")
        
        return status
    
    def should_exclude(self, path: Path) -> bool:
        """检查是否应该排除文件/目录"""
        for pattern in self.exclude_patterns:
            if pattern.startswith("*"):
                # 文件扩展名模式
                if path.name.endswith(pattern[1:]):
                    return True
            else:
                # 目录或文件名模式
                if pattern in str(path):
                    return True
        return False
    
    def copy_item(self, source: Path, target: Path, item_name: str) -> bool:
        """复制单个备份项目"""
        try:
            if source.is_file():
                target.parent.mkdir(parents=True, exist_ok=True)
                if not self.should_exclude(source):
                    shutil.copy2(source, target)
                    return True
            elif source.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                
                copied_count = 0
                for item in source.rglob("*"):
                    if self.should_exclude(item):
                        continue
                    
                    relative_path = item.relative_to(source)
                    target_path = target / relative_path
                    
                    if item.is_file():
                        target_path.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(item, target_path)
                        copied_count += 1
                    elif item.is_dir():
                        target_path.mkdir(parents=True, exist_ok=True)
                
                print(f"   📁 {item_name}: 复制了 {copied_count} 个文件")
                return copied_count > 0
        
        except Exception as e:
            print(f"   ❌ {item_name}: 复制失败 - {e}")
            return False
        
        return False
    
    def create_backup_directory(self, backup_type: str = "full") -> Path:
        """创建备份目录"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"{backup_type}_backup_{timestamp}"
        backup_dir = self.backup_root / backup_name
        backup_dir.mkdir(exist_ok=True)
        
        print(f"📦 创建备份目录: {backup_dir}")
        return backup_dir
    
    def perform_backup(self, backup_type: str = "full", include_optional: bool = True) -> Path:
        """执行备份"""
        print(f"🚀 开始 {backup_type} 备份...")
        print("=" * 50)
        
        # 检查备份项目
        status = self.check_backup_items()
        
        # 创建备份目录
        backup_dir = self.create_backup_directory(backup_type)
        
        # 执行备份
        backed_up = []
        failed = []
        
        for item_name, item_config in self.backup_items.items():
            # 检查是否应该备份这个项目
            if not status[item_name]:
                print(f"   ⚠️  跳过不存在的项目: {item_config['description']}")
                continue
            
            if not include_optional and not item_config["required"]:
                print(f"   ➡️  跳过可选项目: {item_config['description']}")
                continue
            
            if backup_type == "config" and item_name not in ["ai_resources", "config_files"]:
                continue
            
            # 备份项目
            paths = item_config["path"]
            if isinstance(paths, str):
                paths = [paths]
            
            success = False
            for path in paths:
                source_path = self.project_root / path
                if source_path.exists():
                    target_path = backup_dir / path
                    if self.copy_item(source_path, target_path, item_name):
                        success = True
            
            if success:
                backed_up.append(item_name)
                print(f"   ✅ {item_config['description']}: 备份成功")
            else:
                failed.append(item_name)
                print(f"   ❌ {item_config['description']}: 备份失败")
        
        # 创建备份信息文件
        backup_info = self.get_backup_info()
        backup_info.update({
            "backup_type": backup_type,
            "backup_dir": str(backup_dir),
            "backed_up_items": backed_up,
            "failed_items": failed,
            "include_optional": include_optional
        })
        
        info_file = backup_dir / "backup_info.json"
        with open(info_file, 'w', encoding='utf-8') as f:
            json.dump(backup_info, f, indent=2, ensure_ascii=False)
        
        print(f"\n📋 备份信息已保存: {info_file}")
        print(f"📊 备份统计: 成功 {len(backed_up)}, 失败 {len(failed)}")
        
        return backup_dir
    
    def compress_backup(self, backup_dir: Path, format: str = "zip") -> Path:
        """压缩备份"""
        print(f"🗜️  压缩备份为 {format.upper()} 格式...")
        
        if format == "zip":
            archive_path = backup_dir.with_suffix(".zip")
            with zipfile.ZipFile(archive_path, 'w', zipfile.ZIP_DEFLATED) as zf:
                for file_path in backup_dir.rglob("*"):
                    if file_path.is_file():
                        arc_name = file_path.relative_to(backup_dir)
                        zf.write(file_path, arc_name)
        
        elif format == "tar.gz":
            archive_path = backup_dir.with_suffix(".tar.gz")
            with tarfile.open(archive_path, 'w:gz') as tf:
                tf.add(backup_dir, arcname=backup_dir.name)
        
        else:
            raise ValueError(f"不支持的压缩格式: {format}")
        
        # 删除原始目录
        shutil.rmtree(backup_dir)
        
        size_mb = archive_path.stat().st_size / 1024 / 1024
        print(f"✅ 压缩完成: {archive_path} ({size_mb:.2f} MB)")
        
        return archive_path
    
    def list_backups(self) -> List[Dict]:
        """列出所有备份"""
        backups = []
        
        if not self.backup_root.exists():
            return backups
        
        # 查找备份目录
        for item in self.backup_root.iterdir():
            if item.is_dir() and "backup_" in item.name:
                info_file = item / "backup_info.json"
                if info_file.exists():
                    try:
                        with open(info_file, 'r', encoding='utf-8') as f:
                            info = json.load(f)
                        info["backup_path"] = str(item)
                        info["backup_size"] = sum(f.stat().st_size for f in item.rglob("*") if f.is_file())
                        backups.append(info)
                    except Exception as e:
                        print(f"⚠️  读取备份信息失败 {item.name}: {e}")
        
        # 查找压缩备份
        for item in self.backup_root.iterdir():
            if item.is_file() and "backup_" in item.name and item.suffix in [".zip", ".gz"]:
                backups.append({
                    "backup_path": str(item),
                    "backup_size": item.stat().st_size,
                    "timestamp": datetime.fromtimestamp(item.stat().st_mtime).isoformat(),
                    "backup_type": "compressed",
                    "compressed": True
                })
        
        # 按时间排序
        backups.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        
        print(f"📦 找到 {len(backups)} 个备份:")
        for backup in backups:
            timestamp = backup.get("timestamp", "未知时间")
            size_mb = backup.get("backup_size", 0) / 1024 / 1024
            backup_type = backup.get("backup_type", "未知")
            compressed = "压缩" if backup.get("compressed", False) else "目录"
            
            try:
                time_str = datetime.fromisoformat(timestamp.replace("Z", "+00:00")).strftime("%Y-%m-%d %H:%M")
            except:
                time_str = timestamp[:16] if len(timestamp) > 16 else timestamp
            
            print(f"   • {time_str} - {backup_type} ({compressed}, {size_mb:.1f} MB)")
        
        return backups
    
    def cleanup_old_backups(self, keep_count: int = 5):
        """清理旧备份"""
        print(f"🧹 清理旧备份（保留最新 {keep_count} 个）...")
        
        backups = self.list_backups()
        if len(backups) <= keep_count:
            print("   ✅ 备份数量未超过限制，无需清理")
            return
        
        # 删除多余的备份
        to_delete = backups[keep_count:]
        deleted_count = 0
        
        for backup in to_delete:
            backup_path = Path(backup["backup_path"])
            try:
                if backup_path.is_dir():
                    shutil.rmtree(backup_path)
                else:
                    backup_path.unlink()
                deleted_count += 1
                print(f"   🗑️  已删除: {backup_path.name}")
            except Exception as e:
                print(f"   ❌ 删除失败 {backup_path.name}: {e}")
        
        print(f"✅ 清理完成，删除了 {deleted_count} 个旧备份")

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Local AI Assistant 项目备份工具")
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # 创建备份命令
    backup_parser = subparsers.add_parser('create', help='创建备份')
    backup_parser.add_argument('--type', choices=['full', 'config'], default='full',
                              help='备份类型 (默认: full)')
    backup_parser.add_argument('--no-optional', action='store_true',
                              help='不包含可选项目')
    backup_parser.add_argument('--compress', choices=['zip', 'tar.gz'],
                              help='压缩备份')
    
    # 列出备份命令
    list_parser = subparsers.add_parser('list', help='列出所有备份')
    
    # 清理命令
    cleanup_parser = subparsers.add_parser('cleanup', help='清理旧备份')
    cleanup_parser.add_argument('--keep', type=int, default=5,
                               help='保留备份数量 (默认: 5)')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    backup_tool = ProjectBackup()
    
    if args.command == 'create':
        include_optional = not args.no_optional
        backup_dir = backup_tool.perform_backup(
            backup_type=args.type,
            include_optional=include_optional
        )
        
        if args.compress:
            backup_tool.compress_backup(backup_dir, args.compress)
        
        print(f"\n🎉 备份完成！")
    
    elif args.command == 'list':
        backup_tool.list_backups()
    
    elif args.command == 'cleanup':
        backup_tool.cleanup_old_backups(args.keep)

if __name__ == "__main__":
    main()
