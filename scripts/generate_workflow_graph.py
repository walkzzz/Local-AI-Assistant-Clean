#!/usr/bin/env python3
"""
LangGraph 工作流可视化生成器
生成 Local AI Assistant 的工作流图表
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from core.resource_manager import AIResourceManager
from core.tool_definition import init_tools
from core.workflow_builder import build_workflow, print_workflow_graph
from core.log_manager import LogManager

def main():
    print("🎨 Local AI Assistant LangGraph 工作流可视化生成器")
    print("="*60)
    
    try:
        # 初始化组件
        print("📦 初始化组件...")
        rm = AIResourceManager()
        tools = init_tools(rm)
        log_manager = LogManager(log_level='WARNING')
        
        # 构建工作流
        print("🔧 构建 LangGraph 工作流...")
        workflow = build_workflow(rm, tools, log_manager)
        
        # 生成可视化图表
        print("🎯 生成工作流可视化图表...")
        output_dir = print_workflow_graph(workflow, "./workflow_graphs")
        
        if output_dir:
            print(f"\n✅ 工作流图表已生成到目录: {output_dir}")
            print("\n📋 生成的文件包括:")
            graph_dir = Path(output_dir)
            for file in sorted(graph_dir.glob("*")):
                if file.is_file():
                    print(f"  - {file.name}")
        else:
            print("❌ 图表生成失败")
        
        # 显示工作流信息
        print(f"\n📊 工作流信息:")
        print(f"  - 节点数量: 4 个 (Router, Call Tool, Direct Answer, Tool Answer)")
        print(f"  - 可用工具: {len(tools)} 个")
        print(f"  - 支持功能: 智能路由、工具调用、直接回答、结果整合")
        
        print(f"\n🎉 LangGraph 工作流可视化完成!")
        
    except Exception as e:
        print(f"❌ 生成失败: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()