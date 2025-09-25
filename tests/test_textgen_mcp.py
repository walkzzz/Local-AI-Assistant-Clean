#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试脚本：验证更新后的 mota_mcp_textgen_tool 功能
基于 GitHub issue MCP server 的标准实现
"""

import json
import requests
from typing import Dict, Any

def test_textgen_request_parsing():
    """测试文本生成请求参数解析"""
    
    test_cases = [
        {
            "query": "生成200字人工智能发展短文",
            "expected": {
                "content": "人工智能发展",
                "max_length": 200,
                "task_type": "general",
                "temperature": 0.7
            }
        },
        {
            "query": "创意文案：智能家居产品推广 150字",
            "expected": {
                "content": "智能家居产品推广",
                "max_length": 150,
                "task_type": "creative",
                "temperature": 0.9
            }
        },
        {
            "query": "技术摘要：区块链技术应用场景分析 300字",
            "expected": {
                "content": "区块链技术应用场景分析",
                "max_length": 300,
                "task_type": "summary",
                "temperature": 0.3
            }
        },
        {
            "query": "营销文案：环保产品宣传推广",
            "expected": {
                "content": "环保产品宣传推广",
                "max_length": 300,  # 默认值
                "task_type": "marketing",
                "temperature": 0.7
            }
        }
    ]
    
    print("🧪 测试文本生成请求参数解析...")
    print("=" * 60)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📝 测试用例 {i}:")
        print(f"输入: {test_case['query']}")
        
        # 模拟参数解析逻辑
        parsed_params = parse_textgen_query(test_case['query'])
        
        print(f"解析结果: {json.dumps(parsed_params, ensure_ascii=False, indent=2)}")
        print(f"期望结果: {json.dumps(test_case['expected'], ensure_ascii=False, indent=2)}")
        
        # 验证解析结果
        matches = all(
            parsed_params.get(key) == value 
            for key, value in test_case['expected'].items()
        )
        
        status = "✅ 通过" if matches else "❌ 失败"
        print(f"测试状态: {status}")


def parse_textgen_query(query: str) -> Dict[str, Any]:
    """
    模拟 textgen 工具的参数解析逻辑
    基于更新后的 MCP 服务器实现
    """
    import re
    
    # 任务类型识别
    task_mapping = {
        "摘要": "summary",
        "创意": "creative", 
        "技术": "technical",
        "营销": "marketing",
        "文案": "marketing"
    }
    
    detected_task = "general"
    content = query
    
    for task_keyword, task_type in task_mapping.items():
        if task_keyword in query:
            detected_task = task_type
            content = content.replace(task_keyword, "").strip()
            break
    
    # 提取字数要求
    length_pattern = r"(\d+)字"
    length_match = re.search(length_pattern, content)
    if length_match:
        max_length = int(length_match.group(1))
        content = re.sub(length_pattern, "", content).strip()
    else:
        max_length = 300  # 默认值
    
    # 提取温度参数（创意度）
    if "创意" in query or "创新" in query:
        temperature = 0.9
    elif "技术" in query or "专业" in query:
        temperature = 0.3
    else:
        temperature = 0.7
    
    # 清理内容
    content = content.replace("：", "").replace(":", "").strip()
    
    return {
        "content": content,
        "max_length": max_length,
        "temperature": temperature,
        "task_type": detected_task
    }


def test_response_formatting():
    """测试响应格式化"""
    
    print("\n\n🎯 测试响应格式化...")
    print("=" * 60)
    
    # 模拟成功响应
    success_response = {
        "success": True,
        "data": {
            "generated_text": "人工智能（AI）作为21世纪最具革命性的技术之一，正在深刻改变着我们的生活方式和工作模式。从智能语音助手到自动驾驶汽车，从医疗诊断到金融分析，AI技术的应用范围不断扩大。随着深度学习、机器学习等核心技术的不断突破，AI系统变得越来越智能和精准。未来，人工智能将在教育、医疗、交通、制造业等多个领域发挥重要作用，为人类社会带来前所未有的便利和效率提升。同时，我们也需要关注AI发展带来的伦理和安全挑战，确保技术发展与人类福祉相协调。",
            "word_count": 200,
            "task_type": "general"
        }
    }
    
    # 模拟错误响应
    error_response = {
        "success": False,
        "error": {
            "type": "validation_error",
            "message": "内容长度不能少于5个字符"
        }
    }
    
    print("\n📋 成功响应格式化:")
    formatted_success = format_textgen_response(success_response, "mota_mcp_textgen_tool")
    print(formatted_success)
    
    print("\n📋 错误响应格式化:")
    formatted_error = format_textgen_response(error_response, "mota_mcp_textgen_tool")
    print(formatted_error)


def format_textgen_response(response: Dict[str, Any], tool_name: str) -> str:
    """
    模拟 textgen 工具的响应格式化逻辑
    """
    if response.get("success") and "data" in response:
        data = response["data"]
        generated_text = data.get("generated_text", "")
        word_count = data.get("word_count", len(generated_text))
        task_type = data.get("task_type", "general")
        
        task_names = {
            "general": "通用文本",
            "summary": "摘要内容", 
            "creative": "创意文案",
            "technical": "技术文档",
            "marketing": "营销文案"
        }
        
        return f"✅ 【{tool_name}】{task_names.get(task_type, task_type)}生成成功（{word_count}字）：\n\n{generated_text}\n\n提示：内容可以直接使用或进一步编辑"
    
    elif response.get("error"):
        error_info = response["error"]
        error_type = error_info.get("type", "unknown")
        error_message = error_info.get("message", "未知错误")
        
        if error_type == "validation_error":
            return f"❌ 【{tool_name}】参数验证失败：{error_message}"
        elif error_type == "rate_limit":
            return f"❌ 【{tool_name}】请求频率超限，请稍后再试"
        elif error_type == "content_filter":
            return f"❌ 【{tool_name}】内容被过滤，请修改请求内容"
        else:
            return f"❌ 【{tool_name}】服务异常（{error_type}）：{error_message}"
    
    else:
        return f"⚠️ 【{tool_name}】响应格式异常：{str(response)[:150]}..."


def test_mcp_config_validation():
    """测试 MCP 配置验证"""
    
    print("\n\n⚙️ 测试 MCP 配置验证...")
    print("=" * 60)
    
    # 读取更新后的配置
    try:
        with open("ai_resources/tool_config/mcp_config.json", "r", encoding="utf-8") as f:
            config = json.load(f)
        
        textgen_config = config.get("mota_mcp_textgen", {})
        
        print("📄 当前 textgen 工具配置:")
        print(json.dumps(textgen_config, ensure_ascii=False, indent=2))
        
        # 验证必要字段
        required_fields = ["tool_name", "description", "mcp_config"]
        missing_fields = [field for field in required_fields if field not in textgen_config]
        
        if missing_fields:
            print(f"\n❌ 缺少必要字段: {missing_fields}")
        else:
            print("\n✅ 配置字段完整")
        
        # 验证 mcp_config 子字段
        mcp_config = textgen_config.get("mcp_config", {})
        required_mcp_fields = ["endpoint", "method", "headers", "request_params"]
        missing_mcp_fields = [field for field in required_mcp_fields if field not in mcp_config]
        
        if missing_mcp_fields:
            print(f"❌ MCP配置缺少字段: {missing_mcp_fields}")
        else:
            print("✅ MCP配置字段完整")
        
        # 验证新增的验证规则
        validation = mcp_config.get("validation", {})
        if validation:
            print(f"✅ 包含验证规则: {list(validation.keys())}")
        else:
            print("⚠️ 未设置验证规则")
        
        # 验证支持的任务类型
        supported_tasks = mcp_config.get("supported_tasks", [])
        if supported_tasks:
            print(f"✅ 支持任务类型: {supported_tasks}")
        else:
            print("⚠️ 未定义支持的任务类型")
            
    except FileNotFoundError:
        print("❌ 配置文件未找到")
    except json.JSONDecodeError as e:
        print(f"❌ 配置文件JSON格式错误: {e}")
    except Exception as e:
        print(f"❌ 配置验证失败: {e}")


if __name__ == "__main__":
    print("🚀 开始测试更新后的 mota_mcp_textgen_tool")
    print("基于 GitHub issue MCP server 标准实现")
    print("=" * 80)
    
    # 运行所有测试
    test_textgen_request_parsing()
    test_response_formatting() 
    test_mcp_config_validation()
    
    print("\n\n🎉 测试完成！")
    print("=" * 80)
    print("📌 更新要点:")
    print("1. 增强的参数验证和任务类型识别")
    print("2. 改进的错误处理和响应格式化")
    print("3. 符合 MCP 标准的配置结构")
    print("4. 支持多种文本生成场景（通用/摘要/创意/技术/营销）")
    print("5. 智能参数调节（温度、长度等）")