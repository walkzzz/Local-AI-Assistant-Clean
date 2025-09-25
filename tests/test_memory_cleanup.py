#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
记忆清理功能测试程序
测试目的：验证清理记忆功能是否正常工作
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.workflow_builder import clear_all_records
from core.memory_manager import ConversationMemoryManager
from core.log_manager import LogManager
import json
from pathlib import Path

def setup_test_data():
    """创建测试数据"""
    print("🔧 创建测试数据...")
    
    # 1. 创建测试对话记忆
    memory_manager = ConversationMemoryManager(persist_file="./conversation_memory.json")
    memory_manager.add_message("user", "你好，这是测试消息1")
    memory_manager.add_message("assistant", "您好！这是助手的回复1")
    memory_manager.add_message("user", "测试水仙花数代码")
    memory_manager.add_message("assistant", "好的，我来为您生成水仙花数代码...")
    print("   ✅ 创建测试对话记忆")
    
    # 2. 创建测试图片目录和文件
    generated_images_dir = Path("./generated_images")
    generated_images_dir.mkdir(exist_ok=True)
    test_image = generated_images_dir / "test_image_001.png"
    test_image.write_text("fake image content")
    print("   ✅ 创建测试图片文件")
    
    # 3. 创建测试工作流图
    workflow_graphs_dir = Path("./workflow_graphs")
    workflow_graphs_dir.mkdir(exist_ok=True)
    test_graph = workflow_graphs_dir / "test_workflow_graph.mmd"
    test_graph.write_text("graph TD\n    A --> B\n    B --> C")
    print("   ✅ 创建测试工作流图")
    
    # 4. 创建测试向量数据库
    chroma_dir = Path("./chroma_db")
    chroma_dir.mkdir(exist_ok=True)
    (chroma_dir / "test_vector.db").write_text("fake vector data")
    print("   ✅ 创建测试向量数据库")
    
    # 5. 创建测试日志
    logs_dir = Path("./logs")
    logs_dir.mkdir(exist_ok=True)
    test_log = logs_dir / "test_app.log"
    test_log.write_text("2025-01-01 12:00:00 INFO - Test log message\n")
    print("   ✅ 创建测试日志文件")
    
    # 6. 创建测试临时文件
    temp_files = [
        "./temp_file.txt",
        "./conversation_memory.json",
        "./test_output.json"
    ]
    for temp_file in temp_files:
        Path(temp_file).write_text("test content")
    print("   ✅ 创建测试临时文件")
    
    print("🎯 测试数据创建完成！")

def check_test_data_before():
    """检查清理前的数据状态"""
    print("\n🔍 检查清理前的数据状态...")
    
    files_to_check = [
        "./conversation_memory.json",
        "./generated_images/test_image_001.png",
        "./workflow_graphs/test_workflow_graph.mmd",
        "./chroma_db/test_vector.db",
        "./logs/test_app.log"
    ]
    
    existing_files = []
    for file_path in files_to_check:
        if Path(file_path).exists():
            existing_files.append(file_path)
            print(f"   ✅ 存在: {file_path}")
        else:
            print(f"   ❌ 不存在: {file_path}")
    
    print(f"\n📊 清理前统计: 共有 {len(existing_files)} 个测试文件")
    return existing_files

def check_test_data_after():
    """检查清理后的数据状态"""
    print("\n🔍 检查清理后的数据状态...")
    
    files_to_check = [
        "./conversation_memory.json",
        "./generated_images/test_image_001.png",
        "./workflow_graphs/test_workflow_graph.mmd",
        "./chroma_db/test_vector.db",
        "./logs/test_app.log"
    ]
    
    remaining_files = []
    for file_path in files_to_check:
        if Path(file_path).exists():
            remaining_files.append(file_path)
            print(f"   ⚠️  仍存在: {file_path}")
        else:
            print(f"   ✅ 已清理: {file_path}")
    
    print(f"\n📊 清理后统计: 仍有 {len(remaining_files)} 个文件未清理")
    return remaining_files

def test_memory_manager_clear():
    """测试对话记忆管理器的清理功能"""
    print("\n🧠 测试对话记忆管理器清理功能...")
    
    # 创建记忆管理器并添加测试数据
    memory_manager = ConversationMemoryManager(persist_file="./test_memory.json")
    memory_manager.add_message("user", "测试清理功能")
    memory_manager.add_message("assistant", "好的，开始测试")
    
    # 检查记忆是否存在
    summary_before = memory_manager.get_memory_summary()
    print(f"   清理前对话轮数: {summary_before['对话轮数']}")
    
    # 执行清理
    memory_manager.clear_memory()
    
    # 检查清理结果
    summary_after = memory_manager.get_memory_summary()
    print(f"   清理后对话轮数: {summary_after['对话轮数']}")
    
    # 检查文件是否被删除
    if Path("./test_memory.json").exists():
        print("   ❌ 记忆文件未被删除")
        return False
    else:
        print("   ✅ 记忆文件已成功删除")
        return True

def main():
    """主测试函数"""
    print("🚀 记忆清理功能测试开始")
    print("=" * 60)
    
    try:
        # 1. 创建测试数据
        setup_test_data()
        
        # 2. 检查清理前状态
        files_before = check_test_data_before()
        
        # 3. 测试记忆管理器清理
        memory_clear_success = test_memory_manager_clear()
        
        # 4. 执行全面清理
        print("\n🧹 执行全面清理功能...")
        cleanup_results = clear_all_records()
        
        # 5. 显示清理结果
        print("\n📋 详细清理结果:")
        print(f"   状态: {cleanup_results['清理状态']}")
        print(f"   清理文件数: {cleanup_results['清理文件数']}")
        
        if cleanup_results['清理项目']:
            print("\n✅ 成功清理项目:")
            for item in cleanup_results['清理项目']:
                print(f"     {item}")
        
        if cleanup_results['错误记录']:
            print("\n❌ 清理过程中的问题:")
            for error in cleanup_results['错误记录']:
                print(f"     {error}")
        
        # 6. 检查清理后状态
        files_after = check_test_data_after()
        
        # 7. 计算清理效果
        cleaned_files = len(files_before) - len(files_after)
        cleanup_rate = (cleaned_files / len(files_before)) * 100 if files_before else 100
        
        print("\n" + "=" * 60)
        print("🎯 测试结果总结:")
        print(f"   清理前文件数: {len(files_before)}")
        print(f"   清理后文件数: {len(files_after)}")
        print(f"   成功清理文件数: {cleaned_files}")
        print(f"   清理成功率: {cleanup_rate:.1f}%")
        print(f"   记忆管理器清理: {'✅ 成功' if memory_clear_success else '❌ 失败'}")
        print(f"   全面清理状态: {cleanup_results['清理状态']}")
        
        if cleanup_rate >= 80 and memory_clear_success:
            print("\n🎉 记忆清理功能测试通过！")
            return True
        else:
            print("\n⚠️  记忆清理功能存在问题，需要进一步检查")
            return False
            
    except Exception as e:
        print(f"\n❌ 测试过程中出现异常: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    if success:
        print("\n👋 测试完成，清理功能正常工作！")
    else:
        print("\n👋 测试完成，但发现一些问题需要修复。")
    
    exit(0 if success else 1)