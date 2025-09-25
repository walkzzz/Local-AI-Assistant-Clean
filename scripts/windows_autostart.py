#!/usr/bin/env python3
"""
Windows 自动启动配置工具
支持多种自动启动方式
"""

import os
import sys
import subprocess
import winreg
from pathlib import Path

class WindowsAutoStart:
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.app_name = "LocalAIAssistant"
        self.bat_file = self.project_root / "autostart_windows.bat"
        
    def add_to_startup_folder(self):
        """方法1: 添加到启动文件夹"""
        try:
            startup_folder = Path.home() / "AppData/Roaming/Microsoft/Windows/Start Menu/Programs/Startup"
            shortcut_path = startup_folder / f"{self.app_name}.bat"
            
            # 复制批处理文件到启动文件夹
            import shutil
            shutil.copy2(self.bat_file, shortcut_path)
            
            print(f"✅ 已添加到启动文件夹: {shortcut_path}")
            return True
        except Exception as e:
            print(f"❌ 添加到启动文件夹失败: {e}")
            return False
    
    def add_to_registry(self):
        """方法2: 添加到注册表"""
        try:
            # 打开注册表键
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0,
                winreg.KEY_SET_VALUE
            )
            
            # 设置注册表值
            winreg.SetValueEx(
                key,
                self.app_name,
                0,
                winreg.REG_SZ,
                str(self.bat_file)
            )
            
            winreg.CloseKey(key)
            print(f"✅ 已添加到注册表: {self.app_name}")
            return True
        except Exception as e:
            print(f"❌ 添加到注册表失败: {e}")
            return False
    
    def create_scheduled_task(self):
        """方法3: 创建计划任务"""
        try:
            cmd = [
                "schtasks", "/create",
                "/tn", self.app_name,
                "/tr", str(self.bat_file),
                "/sc", "onlogon",
                "/ru", os.getenv("USERNAME"),
                "/f"  # 强制覆盖已存在的任务
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            
            if result.returncode == 0:
                print(f"✅ 已创建计划任务: {self.app_name}")
                return True
            else:
                print(f"❌ 创建计划任务失败: {result.stderr}")
                return False
        except Exception as e:
            print(f"❌ 创建计划任务失败: {e}")
            return False
    
    def remove_autostart(self):
        """移除自动启动设置"""
        removed = []
        
        # 移除启动文件夹中的文件
        try:
            startup_folder = Path.home() / "AppData/Roaming/Microsoft/Windows/Start Menu/Programs/Startup"
            shortcut_path = startup_folder / f"{self.app_name}.bat"
            if shortcut_path.exists():
                shortcut_path.unlink()
                removed.append("启动文件夹")
        except:
            pass
        
        # 移除注册表项
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0,
                winreg.KEY_SET_VALUE
            )
            winreg.DeleteValue(key, self.app_name)
            winreg.CloseKey(key)
            removed.append("注册表")
        except:
            pass
        
        # 移除计划任务
        try:
            cmd = ["schtasks", "/delete", "/tn", self.app_name, "/f"]
            subprocess.run(cmd, capture_output=True, shell=True)
            removed.append("计划任务")
        except:
            pass
        
        if removed:
            print(f"✅ 已移除自动启动设置: {', '.join(removed)}")
        else:
            print("⚠️  未找到自动启动设置")
    
    def check_autostart_status(self):
        """检查自动启动状态"""
        status = []
        
        # 检查启动文件夹
        startup_folder = Path.home() / "AppData/Roaming/Microsoft/Windows/Start Menu/Programs/Startup"
        shortcut_path = startup_folder / f"{self.app_name}.bat"
        if shortcut_path.exists():
            status.append("✅ 启动文件夹")
        else:
            status.append("❌ 启动文件夹")
        
        # 检查注册表
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0,
                winreg.KEY_READ
            )
            winreg.QueryValueEx(key, self.app_name)
            winreg.CloseKey(key)
            status.append("✅ 注册表")
        except:
            status.append("❌ 注册表")
        
        # 检查计划任务
        try:
            cmd = ["schtasks", "/query", "/tn", self.app_name]
            result = subprocess.run(cmd, capture_output=True, shell=True)
            if result.returncode == 0:
                status.append("✅ 计划任务")
            else:
                status.append("❌ 计划任务")
        except:
            status.append("❌ 计划任务")
        
        return status

def main():
    print("🪟 Local AI Assistant Windows 自动启动配置")
    print("="*50)
    
    autostart = WindowsAutoStart()
    
    # 检查当前状态
    print("\n📋 当前自动启动状态:")
    status = autostart.check_autostart_status()
    for s in status:
        print(f"  {s}")
    
    print("\n🔧 可用选项:")
    print("1. 添加到启动文件夹 (推荐)")
    print("2. 添加到注册表")
    print("3. 创建计划任务")
    print("4. 移除所有自动启动设置")
    print("5. 仅检查状态")
    print("0. 退出")
    
    while True:
        try:
            choice = input("\n请选择操作 (0-5): ").strip()
            
            if choice == "0":
                print("👋 退出配置")
                break
            elif choice == "1":
                autostart.add_to_startup_folder()
            elif choice == "2":
                autostart.add_to_registry()
            elif choice == "3":
                autostart.create_scheduled_task()
            elif choice == "4":
                autostart.remove_autostart()
            elif choice == "5":
                status = autostart.check_autostart_status()
                print("\n📋 自动启动状态:")
                for s in status:
                    print(f"  {s}")
            else:
                print("❌ 无效选择，请输入 0-5")
                continue
                
            # 再次检查状态
            print("\n📊 更新后状态:")
            status = autostart.check_autostart_status()
            for s in status:
                print(f"  {s}")
                
        except KeyboardInterrupt:
            print("\n👋 用户取消操作")
            break
        except Exception as e:
            print(f"❌ 操作失败: {e}")

if __name__ == "__main__":
    main()