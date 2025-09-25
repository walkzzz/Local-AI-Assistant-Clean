from langgraph.graph import StateGraph, END
from langchain_core.prompts import PromptTemplate
from langchain_ollama import OllamaLLM
from typing import Dict, Optional, Any, List, Tuple
import os
import datetime
from pathlib import Path
from core.model_router import ModelRouter
import glob
import shutil

def clear_all_records() -> Dict[str, Any]:
    """
    清理所有记录和缓存文件
    包括：对话记忆、模型缓存、生成的图片、工作流图、临时文件等
    
    Returns:
        Dict[str, Any]: 清理结果报告
    """
    cleanup_results = {
        "清理状态": "执行中",
        "清理项目": [],
        "错误记录": [],
        "清理文件数": 0
    }
    
    try:
        # 1. 清理对话记忆文件
        memory_files = [
            "./conversation_memory.json",
            "./core/conversation_memory.json",
            "./memory.json"
        ]
        for memory_file in memory_files:
            if os.path.exists(memory_file):
                try:
                    os.remove(memory_file)
                    cleanup_results["清理项目"].append(f"✅ 删除对话记忆: {memory_file}")
                    cleanup_results["清理文件数"] += 1
                except Exception as e:
                    cleanup_results["错误记录"].append(f"❌ 删除记忆失败: {memory_file} - {str(e)}")
        
        # 2. 清理生成的图片
        image_dirs = ["./generated_images", "./images", "./output_images"]
        for img_dir in image_dirs:
            if os.path.exists(img_dir):
                try:
                    # 删除目录下的所有文件
                    for file_path in glob.glob(os.path.join(img_dir, "*")):
                        if os.path.isfile(file_path):
                            os.remove(file_path)
                            cleanup_results["清理文件数"] += 1
                    cleanup_results["清理项目"].append(f"✅ 清理图片目录: {img_dir}")
                except Exception as e:
                    cleanup_results["错误记录"].append(f"❌ 清理图片失败: {img_dir} - {str(e)}")
        
        # 3. 清理工作流图
        workflow_dirs = ["./workflow_graphs", "./graphs"]
        for workflow_dir in workflow_dirs:
            if os.path.exists(workflow_dir):
                try:
                    for file_path in glob.glob(os.path.join(workflow_dir, "*")):
                        if os.path.isfile(file_path):
                            os.remove(file_path)
                            cleanup_results["清理文件数"] += 1
                    cleanup_results["清理项目"].append(f"✅ 清理工作流图: {workflow_dir}")
                except Exception as e:
                    cleanup_results["错误记录"].append(f"❌ 清理工作流图失败: {workflow_dir} - {str(e)}")
        
        # 4. 清理向量数据库
        vector_dirs = ["./chroma_db", "./vectorstore", "./qdrant_storage"]
        for vector_dir in vector_dirs:
            if os.path.exists(vector_dir):
                try:
                    shutil.rmtree(vector_dir)
                    cleanup_results["清理项目"].append(f"✅ 删除向量数据库: {vector_dir}")
                    cleanup_results["清理文件数"] += 1
                except Exception as e:
                    cleanup_results["错误记录"].append(f"❌ 删除向量库失败: {vector_dir} - {str(e)}")
        
        # 5. 清理日志文件
        log_patterns = ["./logs/*.log", "./log/*.log", "./*.log"]
        for pattern in log_patterns:
            try:
                for log_file in glob.glob(pattern):
                    if os.path.isfile(log_file):
                        os.remove(log_file)
                        cleanup_results["清理文件数"] += 1
                cleanup_results["清理项目"].append(f"✅ 清理日志文件: {pattern}")
            except Exception as e:
                cleanup_results["错误记录"].append(f"❌ 清理日志失败: {pattern} - {str(e)}")
        
        # 6. 清理临时文件
        temp_patterns = ["./temp/*", "./tmp/*", "./__pycache__/*"]
        for pattern in temp_patterns:
            try:
                for temp_file in glob.glob(pattern, recursive=True):
                    if os.path.isfile(temp_file):
                        os.remove(temp_file)
                        cleanup_results["清理文件数"] += 1
                cleanup_results["清理项目"].append(f"✅ 清理临时文件: {pattern}")
            except Exception as e:
                cleanup_results["错误记录"].append(f"❌ 清理临时文件失败: {pattern} - {str(e)}")
        
        # 7. 清理测试生成的文件
        test_patterns = ["./test_*.py", "./debug_*.py", "./verify_*.py"]
        for pattern in test_patterns:
            try:
                for test_file in glob.glob(pattern):
                    if os.path.isfile(test_file) and "fix" not in test_file.lower():
                        # 保留重要的修复测试文件
                        continue
                    # 这里先不删除测试文件，只记录
                cleanup_results["清理项目"].append(f"ℹ️  跳过测试文件: {pattern}")
            except Exception as e:
                cleanup_results["错误记录"].append(f"❌ 处理测试文件失败: {pattern} - {str(e)}")
        
        # 更新最终状态
        if cleanup_results["错误记录"]:
            cleanup_results["清理状态"] = "部分成功"
        else:
            cleanup_results["清理状态"] = "完全成功"
        
    except Exception as e:
        cleanup_results["清理状态"] = "执行失败"
        cleanup_results["错误记录"].append(f"❌ 全局清理异常: {str(e)}")
    
    return cleanup_results

def detect_multiple_tasks(user_query: str) -> List[Tuple[str, str]]:
    """
    检测用户查询中是否包含多个不同类型的任务
    
    重构了任务检测算法，提高准确性和防止误判
    
    Args:
        user_query: 用户查询文本
        
    Returns:
        List[Tuple[str, str]]: [(task_type, task_content), ...]
    """
    tasks = []
    query_lower = user_query.lower()
    
    # 改进的任务检测模板
    task_patterns = {
        'code': {
            'keywords': ["写代码", "编程", "代码", "算法", "程序", "实现", "python", "java", "javascript"],
            'priority_keywords': ["水仙花数", "列表排序", "函数定义", "def ", "function", "class "],
            'weight': 2  # 提高代码生成的权重
        },
        'image': {
            'keywords': ["画图", "生图", "图片", "画", "绘制", "图像", "作画"],
            'priority_keywords': ["水仙花图", "MCP画图", "豆包生图", "生成图片"],
            'weight': 1
        },
        'text': {
            'keywords': ["MCP生成", "文本生成", "写文案", "内容创作", "摘要"],
            'priority_keywords': ["MCP摘要", "MCP写文案", "生成摘要"],
            'weight': 1
        },
        'voice': {
            'keywords': ["语音合成", "文本转语音", "TTS", "音频生成"],
            'priority_keywords': ["MCP语音", "Edge TTS"],
            'weight': 1
        },
        'translate': {
            'keywords': ["翻译", "中英文", "多语言", "互译"],
            'priority_keywords': ["MCP翻译", "Qwen3-MT"],
            'weight': 1
        }
    }
    
    # 检测各类任务
    task_scores = {}
    
    for task_type, pattern in task_patterns.items():
        score = 0
        matched_keywords = []
        
        # 高优先级关键词匹配
        for priority_keyword in pattern['priority_keywords']:
            if priority_keyword in user_query:
                score += 3 * pattern['weight']  # 高优先级关键词的更高分数
                matched_keywords.append(priority_keyword)
        
        # 普通关键词匹配
        for keyword in pattern['keywords']:
            if keyword in user_query:
                score += 1 * pattern['weight']
                matched_keywords.append(keyword)
        
        if score > 0:
            task_scores[task_type] = {'score': score, 'keywords': matched_keywords}
    
    # 特殊处理：水仙花数问题
    if "水仙花数" in user_query:
        # 水仙花数可能同时需要代码和图片
        if "图" in user_query or "画" in user_query:
            # 明确要求图片
            task_scores['image'] = task_scores.get('image', {'score': 0, 'keywords': []})
            task_scores['image']['score'] += 2
            task_scores['image']['keywords'].append("水仙花图片")
        
        # 始终包含代码生成
        task_scores['code'] = task_scores.get('code', {'score': 0, 'keywords': []})
        task_scores['code']['score'] += 3  # 水仙花数是编程问题
        task_scores['code']['keywords'].append("水仙花数代码")
    
    # 过滤低分任务和冲突检测
    min_score_threshold = 2  # 提高阈值，减少误判
    filtered_tasks = {k: v for k, v in task_scores.items() if v['score'] >= min_score_threshold}
    
    # 冲突解决：如果有多个同等分数的任务，选择优先级最高的
    if len(filtered_tasks) > 3:  # 防止过多任务
        # 只保留分数最高的前3个任务
        sorted_tasks = sorted(filtered_tasks.items(), key=lambda x: x[1]['score'], reverse=True)
        filtered_tasks = dict(sorted_tasks[:3])
    
    # 智能任务内容分离
    separators = ["+", "＋", "和", "及", "同时", "还要", "另外", "顺便"]
    
    for task_type in filtered_tasks:
        task_content = user_query
        
        # 尝试提取特定任务的内容
        if task_type == 'code':
            # 代码任务通常在分隔符之前
            for sep in separators:
                if sep in task_content:
                    task_content = task_content.split(sep)[0].strip()
                    break
        elif task_type == 'image':
            # 图片任务通常在分隔符之后
            for sep in separators:
                if sep in task_content:
                    parts = task_content.split(sep)
                    if len(parts) > 1:
                        # 找到包含图片相关关键词的部分
                        for part in parts[1:]:
                            if any(img_keyword in part for img_keyword in ["图", "画"]):
                                task_content = part.strip()
                                break
                    break
        
        # 清理任务内容
        task_content = task_content.strip()
        if task_content:  # 只添加非空内容
            tasks.append((task_type, task_content))
    
    # 记录检测结果
    if len(tasks) > 1:
        task_summary = ", ".join([f"{t[0]}({t[1][:10]}...)" for t in tasks])
        print(f"🔍 多任务检测: {task_summary}")
    elif len(tasks) == 1:
        print(f"🎨 单任务检测: {tasks[0][0]}")
    else:
        print(f"💬 无特定任务检测")
    
    return tasks

def build_workflow(resource_manager, tools: Dict, log_manager) -> Any:
    """构建LangGraph工作流：智能模型路由→工具调用/直接回答→结果整合"""
    model_config = resource_manager.model_config
    
    # 初始化智能模型路由器
    model_router = ModelRouter(log_manager=log_manager)
    log_manager.info(f"智能模型路由器已启用，可用模型: {model_router.list_available_models()}", module="workflow")
    
    # 创建模型实例缓存
    model_cache = {}
    
    def get_llm_for_query(query: str, context: str = "") -> OllamaLLM:
        """根据查询动态选择和获取LLM实例"""
        model_name, model_config_selected = model_router.select_model(query, context)
        
        # 使用缓存避免重复创建
        if model_name not in model_cache:
            model_cache[model_name] = OllamaLLM(
                model=model_name,
                temperature=model_config_selected.get("temperature", model_config["temperature"])
            )
            log_manager.debug(f"创建新模型实例: {model_name}", module="workflow")
        
        return model_cache[model_name]

    # 1. 路由决策节点：关键词匹配→多任务检测→LLM二次判断
    def mcp_router(state: Dict) -> Dict:
        try:
            user_query = state.get("user_query", "")
            memory_context = state.get("memory_context", "")
            log_manager.debug(f"路由决策：用户查询={user_query[:50]}...", module="workflow")

            # 多任务检测：检查是否包含多个不同类型的任务
            try:
                detected_tasks = detect_multiple_tasks(user_query)
                if len(detected_tasks) > 1:
                    state["multi_tasks"] = detected_tasks
                    log_manager.info(f"检测到多任务请求：{detected_tasks}", module="workflow")
                    return state
            except Exception as e:
                log_manager.error(f"多任务检测失败: {str(e)[:50]}...", module="workflow")
                # 继续执行单任务逻辑

            # 关键词优先匹配工具
            matched_tool = None
            try:
                for tool_name, _ in tools.items():
                    tool_config = next((t for t in resource_manager.tool_config if t["tool_name"] == tool_name), None)
                    if tool_config and any(keyword in user_query for keyword in tool_config["trigger_keywords"]):
                        matched_tool = tool_name
                        break
            except Exception as e:
                log_manager.error(f"关键词匹配失败: {str(e)[:50]}...", module="workflow")

            # 特殊处理编程任务：优先匹配代码生成需求
            if not matched_tool and any(keyword in user_query for keyword in ["写代码", "编程", "水仙花数", "算法", "代码实现", "程序"]):
                matched_tool = "mota_mcp_codegen_tool"
                log_manager.info(f"特殊匹配到代码生成工具：{matched_tool}", module="workflow")

            # 特殊处理MCP文本生成：更宽松的匹配条件
            if not matched_tool and any(keyword in user_query for keyword in ["MCP生成", "MCP写", "生成", "写文", "文本生成"]):
                matched_tool = "mota_mcp_textgen_tool"
                log_manager.info(f"特殊匹配到MCP文本生成工具", module="workflow")

            # 特殊处理图像生成：识别"画图"、"生图"等需求
            if not matched_tool and any(keyword in user_query for keyword in ["画图", "生图", "图片", "画", "MCP画图", "豆包生图"]):
                matched_tool = "mota_mcp_imagegen_tool"
                log_manager.info(f"特殊匹配到图像生成工具：{matched_tool}", module="workflow")

            if matched_tool:
                state["tool_choice"] = matched_tool
                log_manager.info(f"关键词匹配工具：{matched_tool}", module="workflow")
                return state

            # LLM结合上下文判断是否调用工具
            try:
                judgment_prompt = PromptTemplate(
                    template="""历史上下文：{memory_context}
用户问题：{user_query}
工具列表：
{tool_list}
是否需要调用工具？仅输出"需要调用工具"或"无需调用工具"。

重要说明：请务必使用中文进行判断和回答。""",
                    input_variables=["memory_context", "user_query", "tool_list"]
                )
                tool_list_str = "\n".join([
                    f"- {t['tool_name']}：{t['description']}" for t in resource_manager.tool_config
                ])
                llm_judgment = get_llm_for_query(user_query, memory_context).invoke(judgment_prompt.format(
                    memory_context=memory_context,
                    user_query=user_query,
                    tool_list=tool_list_str
                )).strip()
                log_manager.debug(f"LLM判断结果：{llm_judgment}", module="workflow")

                if "需要调用工具" in llm_judgment:
                    # LLM选择具体工具
                    try:
                        tool_choice_prompt = PromptTemplate(
                            template="""历史上下文：{memory_context}
用户问题：{user_query}
工具名列表：[{tool_names}]
选一个最匹配的工具，仅输出工具名。

重要说明：请务必使用中文进行判断。""",
                            input_variables=["memory_context", "user_query", "tool_names"]
                        )
                        tool_names = ",".join(tools.keys())
                        tool_choice = get_llm_for_query(user_query, memory_context).invoke(tool_choice_prompt.format(
                            memory_context=memory_context,
                            user_query=user_query,
                            tool_names=tool_names
                        )).strip()
                        state["tool_choice"] = tool_choice
                        log_manager.info(f"LLM选择工具：{state['tool_choice']}", module="workflow")
                        return state
                    except Exception as e:
                        log_manager.error(f"LLM工具选择失败: {str(e)[:50]}...", module="workflow")
                        # 使用默认工具或直接回答
                else:
                    log_manager.info("无需调用工具，直接生成回答", module="workflow")
                    return state
            except Exception as e:
                log_manager.error(f"LLM判断失败: {str(e)[:50]}...", module="workflow")
                # 默认不调用工具，直接回答

            return state
            
        except Exception as e:
            log_manager.error(f"路由器全局异常: {str(e)}", module="workflow")
            # 返回安全的默认状态
            state["error"] = f"路由器异常: {str(e)[:50]}..."
            return state

    # 2. 多任务处理节点：处理包含多个不同类型任务的请求
    def multi_task_handler(state: Dict) -> Dict:
        try:
            multi_tasks = state.get("multi_tasks", [])
            user_query = state.get("user_query", "")
            log_manager.info(f"开始处理多任务：{len(multi_tasks)}个任务", module="workflow")
            
            task_results = []
            
            for task_type, task_content in multi_tasks:
                log_manager.info(f"正在处理任务类型：{task_type}", module="workflow")
                
                try:
                    if task_type == "code":
                        # 调用代码生成工具
                        if "mota_mcp_codegen_tool" in tools:
                            try:
                                result = tools["mota_mcp_codegen_tool"].invoke({"query": task_content})
                                task_results.append(f"💻 **代码生成结果**：\n{result}")
                            except Exception as e:
                                error_msg = f"❌ 代码生成异常：{str(e)[:50]}..."
                                task_results.append(error_msg)
                                log_manager.error(error_msg, module="workflow")
                        else:
                            task_results.append("❌ 代码生成工具不可用")
                            
                    elif task_type == "image":
                        # 调用图像生成工具
                        if "mota_mcp_imagegen_tool" in tools:
                            try:
                                result = tools["mota_mcp_imagegen_tool"].invoke({"query": task_content})
                                task_results.append(f"🎨 **图像生成结果**：\n{result}")
                            except Exception as e:
                                error_msg = f"❌ 图像生成异常：{str(e)[:50]}..."
                                task_results.append(error_msg)
                                log_manager.error(error_msg, module="workflow")
                        else:
                            task_results.append("❌ 图像生成工具不可用")
                            
                    elif task_type == "text":
                        # 调用文本生成工具
                        if "mota_mcp_textgen_tool" in tools:
                            try:
                                result = tools["mota_mcp_textgen_tool"].invoke({"query": task_content})
                                task_results.append(f"✍️ **文本生成结果**：\n{result}")
                            except Exception as e:
                                error_msg = f"❌ 文本生成异常：{str(e)[:50]}..."
                                task_results.append(error_msg)
                                log_manager.error(error_msg, module="workflow")
                        else:
                            task_results.append("❌ 文本生成工具不可用")
                            
                except Exception as e:
                    error_msg = f"❌ 任务处理异常（{task_type}）：{str(e)[:50]}..."
                    task_results.append(error_msg)
                    log_manager.error(error_msg, module="workflow")
            
            # 整合所有任务结果
            state["multi_task_results"] = task_results
            combined_result = "\n\n" + "="*60 + "\n\n".join(task_results)
            state["tool_result"] = combined_result
            
            log_manager.info(f"多任务处理完成，共{len(task_results)}个结果", module="workflow")
            return state
            
        except Exception as e:
            error_msg = f"多任务处理器全局异常: {str(e)}"
            log_manager.error(error_msg, module="workflow")
            state["tool_result"] = f"❌ {error_msg}"
            state["error"] = error_msg
            return state

    # 3. 工具调用节点：统一执行工具逻辑
    def call_tool_node(state: Dict) -> Dict:
        try:
            tool_choice = state.get("tool_choice", "").strip()
            user_query = state.get("user_query", "")
            
            if not tool_choice:
                error_msg = "工具选择为空，无法调用工具"
                log_manager.error(error_msg, module="workflow")
                state["tool_result"] = f"❌ {error_msg}"
                return state
                
            log_manager.info(f"调用工具：{tool_choice}", module="workflow")
            
            if tool_choice not in tools:
                error_msg = f"未找到工具：{tool_choice}"
                log_manager.error(error_msg, module="workflow")
                state["tool_result"] = f"❌ {error_msg}"
                return state
            
            try:
                # 尝试调用工具
                result = tools[tool_choice].invoke({"query": user_query})
                state["tool_result"] = result
                log_manager.debug(f"工具调用结果：{str(result)[:100]}...", module="workflow")
                return state
                
            except Exception as tool_error:
                # 工具调用失败，尝试回退策略
                error_msg = f"工具调用异常：{str(tool_error)[:80]}..."
                log_manager.error(error_msg, module="workflow")
                
                # 回退策略：提供备用响应
                fallback_response = f"❌ 【{tool_choice}】{error_msg}\n\n🔄 **备用方案**：您的请求已收到，但对应工具暂时不可用。请稍后再试或描述您的需求以便我使用其他方式帮助您。"
                state["tool_result"] = fallback_response
                return state
                
        except Exception as e:
            error_msg = f"工具调用节点全局异常: {str(e)}"
            log_manager.error(error_msg, module="workflow")
            state["tool_result"] = f"❌ {error_msg}"
            state["error"] = error_msg
            return state

    # 4. 直接回答节点：基于常识+上下文
    def direct_answer_node(state: Dict) -> Dict:
        try:
            user_query = state.get("user_query", "")
            memory_context = state.get("memory_context", "")
            error = state.get("error", "")
            
            log_manager.info("进入直接回答节点", module="workflow")
            
            # 如果有错误，先处理错误信息
            if error:
                log_manager.warning(f"检测到错误状态：{error}", module="workflow")
                error_response = f"❌ 系统处理异常：{error}\n\n🔄 **备用方案**：我将尝试直接回答您的问题。"
                state["final_answer"] = error_response
                return state
            
            try:
                answer_prompt = PromptTemplate(
                    template="""历史上下文：{memory_context}
基于常识回答（不超过{max_len}字）：{user_query}

重要说明：请务必全程使用中文回答，即使用户用其他语言提问也要用中文回答。""",
                    input_variables=["memory_context", "user_query", "max_len"]
                )
                
                answer = get_llm_for_query(user_query, memory_context).invoke(answer_prompt.format(
                    memory_context=memory_context,
                    user_query=user_query,
                    max_len=model_config["answer_max_len"]
                )).strip()
                
                state["final_answer"] = answer
                log_manager.debug(f"直接回答结果：{answer[:50]}...", module="workflow")
                return state
                
            except Exception as llm_error:
                # LLM调用失败，提供备用回答
                error_msg = f"LLM调用异常: {str(llm_error)[:50]}..."
                log_manager.error(error_msg, module="workflow")
                
                fallback_answer = f"❌ {error_msg}\n\n🔄 **备用回答**：您的问题已收到，但系统暂时无法生成回答。请检查网络连接或稍后再试。如果问题持续，请联系管理员。"
                state["final_answer"] = fallback_answer
                return state
                
        except Exception as e:
            error_msg = f"直接回答节点全局异常: {str(e)}"
            log_manager.error(error_msg, module="workflow")
            state["final_answer"] = f"❌ {error_msg}"
            return state

    # 5. 工具结果整合节点：结合工具输出生成回答
    def tool_answer_node(state: Dict) -> Dict:
        try:
            user_query = state.get("user_query", "")
            memory_context = state.get("memory_context", "")
            tool_result = state.get("tool_result", "")
            error = state.get("error", "")
            
            log_manager.info("进入工具结果整合节点", module="workflow")
            
            # 如果有错误或工具结果为空，先处理异常情况
            if error or not tool_result:
                log_manager.warning(f"检测到异常状态 - 错误: {error}, 工具结果: {bool(tool_result)}", module="workflow")
                error_response = f"❌ 处理异常：{error or '工具结果为空'}\n\n🔄 **备用处理**：我将直接为您解答问题。"
                
                # 尝试生成直接回答
                try:
                    fallback_prompt = PromptTemplate(
                        template="""用户问题：{user_query}
历史上下文：{memory_context}

由于工具调用失败，请基于常识直接回答用户问题（不超过{max_len}字）。

重要说明：请务必全程使用中文回答。""",
                        input_variables=["user_query", "memory_context", "max_len"]
                    )
                    
                    fallback_answer = get_llm_for_query(user_query, memory_context).invoke(fallback_prompt.format(
                        user_query=user_query,
                        memory_context=memory_context,
                        max_len=model_config["answer_max_len"]
                    )).strip()
                    
                    state["final_answer"] = f"{error_response}\n\n{fallback_answer}"
                    return state
                    
                except Exception as fallback_error:
                    log_manager.error(f"备用回答生成失败: {str(fallback_error)[:50]}...", module="workflow")
                    state["final_answer"] = f"{error_response}\n\n❌ 系统暂时无法提供回答，请稍后再试。"
                    return state
            
            # 正常情况：整合工具结果
            try:
                answer_prompt = PromptTemplate(
                    template="""历史上下文：{memory_context}
结合工具结果整理回答（不超过{max_len}字）：
用户问题：{user_query}
工具结果：{tool_result}

重要说明：请务必全程使用中文回答，即使用户用其他语言提问也要用中文回答。""",
                    input_variables=["memory_context", "user_query", "tool_result", "max_len"]
                )
                
                answer = get_llm_for_query(user_query, memory_context).invoke(answer_prompt.format(
                    memory_context=memory_context,
                    user_query=user_query,
                    tool_result=tool_result,
                    max_len=model_config["answer_max_len"]
                )).strip()
                
                state["final_answer"] = answer
                log_manager.debug(f"工具整合回答结果：{answer[:50]}...", module="workflow")
                return state
                
            except Exception as llm_error:
                # LLM整合失败，直接返回工具结果
                error_msg = f"LLM整合失败: {str(llm_error)[:50]}..."
                log_manager.error(error_msg, module="workflow")
                
                state["final_answer"] = f"🔧 **工具结果**：\n{tool_result}\n\n❌ **整合异常**：{error_msg}"
                return state
                
        except Exception as e:
            error_msg = f"工具结果整合节点全局异常: {str(e)}"
            log_manager.error(error_msg, module="workflow")
            
            # 尝试直接返回工具结果
            tool_result = state.get("tool_result", "")
            if tool_result:
                state["final_answer"] = f"🔧 **工具结果**：\n{tool_result}\n\n❌ **系统异常**：{error_msg}"
            else:
                state["final_answer"] = f"❌ {error_msg}"
            return state

    # 定义工作流状态与节点
    workflow = StateGraph(dict)

    # 添加节点
    workflow.add_node("router", mcp_router)
    workflow.add_node("multi_task_handler", multi_task_handler)
    workflow.add_node("call_tool", call_tool_node)
    workflow.add_node("direct_answer", direct_answer_node)
    workflow.add_node("tool_answer", tool_answer_node)

    # 条件路由函数
    def route_condition(state) -> str:
        """根据状态中的不同标识决定路由
        
        Args:
            state: 工作流状态，期望为字典类型
            
        Returns:
            str: 路由目标节点名称
        """
        # 防御性编程：确保state是字典类型
        if not isinstance(state, dict):
            log_manager.error(f"路由条件函数接收到非字典类型的state: {type(state)}", module="workflow")
            # 尝试从字符串中提取状态信息
            if isinstance(state, str):
                try:
                    import json
                    state = json.loads(state)
                except (json.JSONDecodeError, ValueError):
                    log_manager.warning("无法解析state字符串，使用默认路由", module="workflow")
                    return "direct_answer"
            else:
                log_manager.warning(f"state类型错误: {type(state)}，使用默认路由", module="workflow")
                return "direct_answer"
        
        # 记录路由决策过程
        multi_tasks = state.get("multi_tasks")
        tool_choice = state.get("tool_choice")
        
        if multi_tasks:
            log_manager.debug(f"路由到多任务处理器，任务数: {len(multi_tasks) if isinstance(multi_tasks, list) else 'unknown'}", module="workflow")
            return "multi_task_handler"
        elif tool_choice:
            log_manager.debug(f"路由到工具调用，选择工具: {tool_choice}", module="workflow")
            return "call_tool"
        else:
            log_manager.debug("路由到直接回答", module="workflow")
            return "direct_answer"

    # 定义流程边（条件路由）
    workflow.add_conditional_edges(
        "router",
        route_condition,
        {
            "multi_task_handler": "multi_task_handler",
            "call_tool": "call_tool",
            "direct_answer": "direct_answer"
        }
    )
    workflow.add_edge("multi_task_handler", "tool_answer")
    workflow.add_edge("call_tool", "tool_answer")
    workflow.add_edge("direct_answer", END)
    workflow.add_edge("tool_answer", END)

    # 设置入口节点
    workflow.set_entry_point("router")
    return workflow.compile()


def print_workflow_graph(workflow, output_dir: str = "./workflow_graphs") -> str:
    """生成工作流可视化图像（支持多种格式）"""
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    base_filename = f"langgraph_workflow_{timestamp}"
    
    results = []
    
    try:
        # 优先生成 Mermaid 文本格式（最可靠）
        try:
            mermaid_path = output_path / f"{base_filename}.mmd"
            mermaid_content = workflow.get_graph().draw_mermaid()
            with open(mermaid_path, "w", encoding="utf-8") as f:
                f.write(mermaid_content)
            results.append(f"✅ Mermaid 文件已生成: {mermaid_path}")
        except Exception as e:
            results.append(f"⚠️  Mermaid 生成失败: {str(e)[:50]}...")
        
        # 生成 ASCII 文本图（本地生成，最稳定）
        try:
            ascii_path = output_path / f"{base_filename}.txt"
            ascii_content = generate_ascii_workflow_graph()
            with open(ascii_path, "w", encoding="utf-8") as f:
                f.write(ascii_content)
            results.append(f"✅ ASCII 图已生成: {ascii_path}")
        except Exception as e:
            results.append(f"⚠️  ASCII 图生成失败: {str(e)[:50]}...")
        
        # 尝试生成 PNG 图像（可能因网络问题失败）
        try:
            png_path = output_path / f"{base_filename}.png"
            with open(png_path, "wb") as f:
                f.write(workflow.get_graph().draw_mermaid_png())
            results.append(f"✅ PNG 图像已生成: {png_path}")
        except Exception as e:
            error_detail = str(e)[:80]
            if "https://mermaid.ink" in error_detail or "Failed to reach" in error_detail:
                results.append(f"⚠️  PNG 生成失败: 网络无法访问 mermaid.ink 在线渲染服务")
                results.append(f"   💡 建议: 使用 Mermaid 文件(.mmd)在本地工具中查看，或配置代理")
            else:
                results.append(f"⚠️  PNG 生成失败: {error_detail}")
        
        print("\n🎨 LangGraph 工作流图生成结果:")
        for result in results:
            print(f"  {result}")
        
        return str(output_path)
        
    except Exception as e:
        error_msg = f"❌ 生成工作流图失败: {str(e)}"
        print(error_msg)
        return ""


def generate_ascii_workflow_graph() -> str:
    """生成 ASCII 艺术风格的工作流图"""
    return """# Local AI Assistant LangGraph 工作流

┌──────────────────────────────────────────────────┐
│                    🚀 用户输入                     │
└──────────────────┬──────────────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────────────┐
│            🧠 Router 节点 (路由决策)            │
│  1. 关键词匹配检查                            │
│  2. LLM 智能判断是否需要工具              │
│  3. 选择具体工具或直接回答              │
└───────────────┬───────────────────────────────────┘
               │
    ╭──────────┴──────────╮
    │                      │
    ▼                      ▼
┌─────────────────────────┐   ┌─────────────────────────┐
│   🔧 Call Tool 节点   │   │  💬 Direct Answer   │
│  调用选中的工具执行   │   │     直接生成回答     │
└──────────┬───────────────┘   └──────────┬───────────────┘
           │                             │
           ▼                             ▼
┌─────────────────────────┐      ┌─────────────────────────┐
│  🔄 Tool Answer 节点  │      │      🏁 结束       │
│  整合工具结果和问题   │      └─────────────────────────┘
└──────────┬───────────────┘
           │
           ▼
    ┌─────────────────────────┐
    │      🏁 结束       │
    └─────────────────────────┘
"""