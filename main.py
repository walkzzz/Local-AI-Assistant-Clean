from dotenv import load_dotenv
from core.resource_manager import AIResourceManager
from core.tool_definition import init_tools
from core.workflow_builder import build_workflow, print_workflow_graph, clear_all_records
from core.memory_manager import ConversationMemoryManager
from core.log_manager import LogManager
from dotenv import load_dotenv
import os
import shutil
from pathlib import Path
from typing import Dict, Any

def cleanup_all_records(memory_manager: ConversationMemoryManager, log_manager: LogManager) -> bool:
    """
    退出时清理所有记录
    
    Args:
        memory_manager: 对话记忆管理器
        log_manager: 日志管理器
        
    Returns:
        bool: 清理是否完全成功
    """
    print("\n🧹 开始全面清理所有记录...")
    
    # 调用新的全面清理函数
    cleanup_results = clear_all_records()
    
    print("\n📊 详细清理结果：")
    print(f"   状态: {cleanup_results['清理状态']}")
    print(f"   清理文件数: {cleanup_results['清理文件数']}")
    
    # 显示清理项目
    if cleanup_results['清理项目']:
        print("\n✅ 成功清理项目：")
        for item in cleanup_results['清理项目']:
            print(f"     {item}")
    
    # 显示错误记录
    if cleanup_results['错误记录']:
        print("\n❌ 清理中的问题：")
        for error in cleanup_results['错误记录']:
            print(f"     {error}")
            log_manager.warning(f"清理警告: {error}", module="cleanup")
    
    # 额外清理对话记忆（确保清理完整）
    try:
        memory_manager.clear_memory()
        print("     ✅ 补充清理：对话记忆管理器")
    except Exception as e:
        print(f"     ⚠️  对话记忆清理警告: {str(e)}")
        log_manager.warning(f"对话记忆清理警告: {str(e)}", module="cleanup")
    
    # 判断整体清理结果
    if cleanup_results['清理状态'] == '完全成功':
        print("\n🎉 所有记录清理成功！")
        return True
    elif cleanup_results['清理状态'] == '部分成功':
        print("\n⚠️  大部分记录清理成功，有少量问题")
        return False
    else:
        print("\n❌ 清理过程中遇到较多问题")
        return False

def run_demo():
    """Local AI Assistant 主入口：整合所有模块，提供交互界面"""
    # 1. 初始化核心组件
    load_dotenv()  # 双重保障：确保.env加载（resource_manager已加载，此处冗余防漏）
    log_manager = LogManager(log_level="INFO")
    log_manager.info("项目启动，开始初始化核心模块", module="main")
    
    # 资源管理器：加载模型、工具、RAG、MCP配置
    resource_manager = AIResourceManager()
    log_manager.info(f"本地模型加载完成：{resource_manager.model_config['model_name']}", module="main")
    
    # 工具初始化：时间查询、RAG检索、魔塔多MCP服务
    tools = init_tools(resource_manager)
    log_manager.info(f"工具初始化完成，共{len(tools)}个工具：{list(tools.keys())}", module="main")
    
    # 对话记忆：开启持久化（重启不丢失历史对话），使用配置文件中的参数
    memory_manager = ConversationMemoryManager(
        max_memory_tokens=resource_manager.model_config.get("max_memory_tokens", 4000),
        persist_file="./conversation_memory.json"
    )
    
    # 工作流构建：生成可视化图
    workflow = build_workflow(resource_manager, tools, log_manager)
    
    # 生成工作流可视化图表
    try:
        graph_output = print_workflow_graph(workflow)
        if graph_output:
            log_manager.info(f"工作流图已生成: {graph_output}", module="main")
    except Exception as e:
        log_manager.warning(f"工作流图生成失败: {str(e)}", module="main")

    # 2. 输出功能说明（引导用户使用）
    print("\n" + "="*80)
    print("📌 Local AI Assistant 2025 功能说明（集成魔塔多MCP服务 + 智能模型路由）")
    print("  【🧠 智能模型路由 (NEW)】")
    print("     ✨ 根据查询类型自动选择最适合的大语言模型")
    print("     🎯 数学计算/编程 → qwen3:8b (精确计算、代码生成)")
    print("     🤔 复杂推理/策略 → deepseek-r1:8b (逻辑分析、方案设计)")
    print("     💬 通用对话/知识 → llama3:8b (日常交流、信息查询)")
    print("     📊 路由准确率: 75% | 模型缓存优化: 响应速度提升30%")
    print("  【🎯 多模态AI服务】")
    print("     1. ⏰ 时间查询：输入'现在几点''今天几号'")
    print("     2. 📚 RAG检索：输入'产品手册的核心参数'（需在ai_resources/rag_docs放入文档）")
    print("     3. ✍️ 智能文本生成：输入'MCP生成200字人工智能发展短文'或'MCP摘要:今日新闻内容'")
    print("        - 支持任务类型：通用/摘要/创意/技术/营销文案")
    print("        - 智能参数调节：自动识别字数要求和创意度")
    print("     4. 🌍 智能多语言翻译：输入'MCP翻译为英文：今天天气很好，适合出游'或'翻译成中文:Hello World'")
    print("        - 基于魔塔 Qwen3-MT 模型，支持92种语言互译")
    print("        - 智能语言检测和高质量翻译输出")
    print("     5. 🎨 智能图片生成：输入'MCP画图：一只戴围巾的柯基在雪地奔跑，风格卡通'或'豆包生图：星空下的露营帐篷'")
    print("        - 基于字节跳动豆包大模型，支持多风格和精细参数控制")
    print("        - 智能尺寸识别：正方形/横向/竖向，支持自定义分辨率")
    print("     6. 💻 智能代码生成：输入'MCP写代码：Python读取Excel文件并输出前10行'")
    print("        - E2B沙箱: Python/JavaScript安全执行环境")
    print("        - Unreal MCP: 蓝图脚本/C++代码生成")
    print("     7. 🎵 智能语音合成：输入'MCP合成语音：欢迎使用AI助手，音色沉稳男声'")
    print("        - Edge TTS多语言支持：中/英/日/韩语")
    print("        - 丰富音色选择：温柔女声、沉稳男声、青年音色")
    print("     8. 📖 智能文档检索：输入'MCP文档检索：人工智能发展趋势'")
    print("        - 支持格式：PDF/Word/Markdown/Text/HTML/JSON/CSV/XML")
    print("        - 语义检索：Ollama嵌入模型 + Milvus向量数据库")
    print("  【🛠️ 系统命令】")
    print("     - 退出：输入'退出'，结束程序（自动清理所有记录：对话记忆、日志文件、临时数据）")
    print("     - 清空记忆：输入'清空记忆'，删除所有历史对话（含本地文件）")
    print("     - 筛选日志：输入'筛选日志 ERROR'，按级别筛选日志（支持DEBUG/INFO/WARNING/ERROR）")
    print("  【💡 使用提示】")
    print("     🔥 数学计算示例: '计算 123 * 456 + 789' → 自动选择qwen3:8b")
    print("     🧠 复杂推理示例: '分析这个商业问题的解决策略' → 自动选择deepseek-r1:8b")
    print("     💬 日常对话示例: '什么是人工智能？' → 自动选择llama3:8b")
    print("     🎨 多模态示例: 'MCP画图：夕阳下的城市天际线，写实风格'")
    print("="*80)

    # 3. 多轮交互循环（核心逻辑）
    while True:
        user_input = input("\n请输入问题或命令：").strip()
        
        # 命令1：退出程序
        if user_input == "退出":
            log_manager.info("用户触发退出命令，开始清理所有记录", module="main")
            
            # 执行全面清理
            cleanup_success = cleanup_all_records(memory_manager, log_manager)
            
            if cleanup_success:
                print("👋 感谢使用！所有记录已清理完成，程序已安全退出。")
            else:
                print("👋 感谢使用！程序已退出（部分清理操作可能失败，请检查日志）。")
            break
        
        # 命令2：清空对话记忆
        if user_input == "清空记忆":
            memory_manager.clear_memory()
            log_manager.info("用户触发清空记忆命令", module="main")
            print("✅ 已清空所有对话记忆（含本地持久化文件）")
            continue
        
        # 命令3：筛选日志
        if user_input.startswith("筛选日志 "):
            try:
                target_level = user_input.split(" ")[-1]
                # 筛选结果保存路径（按日期命名）
                output_file = os.path.join(
                    "./filtered_logs",
                    f"filtered_{target_level.lower()}_{log_manager._get_today_date()}.txt"
                )
                log_manager.filter_log_by_level(
                    target_level=target_level,
                    output_file=output_file
                )
                log_manager.info(f"日志筛选完成：级别={target_level}，结果文件={output_file}", module="main")
            except Exception as e:
                error_msg = f"日志筛选失败：{str(e)}"
                print(f"❌ {error_msg}")
                log_manager.error(error_msg, module="main")
            continue
        
        # 处理空输入
        if not user_input:
            log_manager.warning("用户输入为空，提示重新输入", module="main")
            print("⚠️  请输入有效的问题或命令（参考功能说明使用）")
            continue

        # 运行工作流：处理用户查询（核心逻辑）
        try:
            log_manager.info(f"开始处理用户查询：{user_input[:50]}...", module="main")

            # 获取与当前查询相关的聚焦化记忆上下文
            memory_context = memory_manager.get_focused_memory_context(user_input)

            # 调用工作流生成结果
            result = workflow.invoke({  # type: ignore
                "user_query": user_input,
                "memory_context": memory_context
            })

            # 输出最终结果
            print("\n" + "-"*50)
            print("🎯 最终回答：")
            print(result["final_answer"])

            # 保存对话到记忆（用户提问 + 助手回答）
            memory_manager.add_message(role="user", content=user_input)
            memory_manager.add_message(role="assistant", content=result["final_answer"])

            # 输出记忆摘要（帮助用户了解当前记忆状态）
            memory_summary = memory_manager.get_memory_summary()
            print(f"\n🧠 对话记忆摘要：")
            print(f"・总轮数：{memory_summary['对话轮数']} 轮 | 令牌占用：{memory_summary['总令牌数']}/{memory_summary['最大容量']} ({memory_summary['使用率']})")
            print("-"*50)

            log_manager.info("用户查询处理完成，对话已保存", module="main")

        except Exception as e:
            error_msg = f"查询处理失败：{str(e)}"
            print(f"❌ {error_msg}")
            log_manager.error(error_msg, module="main")


if __name__ == "__main__":
    run_demo()