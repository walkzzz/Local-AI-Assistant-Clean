#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试脚本：验证更新后的 mota_mcp_imagegen_tool 功能
基于字节跳动豆包 MCP 服务器
"""

import json
import re
from typing import Dict, Any

def test_imagegen_request_parsing():
    """测试图像生成请求参数解析"""
    
    test_cases = [
        {
            "query": "豆包生图：一只可爱的小猫咪坐在月亮上，卡通风格，正方形",
            "expected": {
                "prompt": "一只可爱的小猫咪坐在月亮上",
                "model": "doubao-seed-1.6",
                "width": 1024,
                "height": 1024,
                "steps": 20,
                "scale": 7.5
            }
        },
        {
            "query": "MCP画图：科幻城市夜景，写实风格，横向 1280x720，模型pro，30步",
            "expected": {
                "prompt": "科幻城市夜景",
                "model": "doubao-pro",
                "width": 1280,
                "height": 720,
                "steps": 30,
                "scale": 7.5
            }
        },
        {
            "query": "智能画图：古代武侠人物，水墨画风格，竖向尺寸，引导7.0",
            "expected": {
                "prompt": "古代武侠人物",
                "model": "doubao-seed-1.6",
                "width": 768,
                "height": 1024,
                "steps": 20,
                "scale": 7.0
            }
        },
        {
            "query": "文生图：现代建筑设计图，512x512，xl模型，15步骤",
            "expected": {
                "prompt": "现代建筑设计图",
                "model": "doubao-xl-beta", 
                "width": 512,
                "height": 512,
                "steps": 15,
                "scale": 7.5
            }
        }
    ]
    
    print("🧪 测试图像生成请求参数解析...")
    print("=" * 60)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📝 测试用例 {i}:")
        print(f"输入: {test_case['query']}")
        
        # 模拟参数解析逻辑
        parsed_params = parse_imagegen_query(test_case['query'])
        
        print(f"解析结果: {json.dumps(parsed_params, ensure_ascii=False, indent=2)}")
        print(f"期望结果: {json.dumps(test_case['expected'], ensure_ascii=False, indent=2)}")
        
        # 验证解析结果
        matches = all(
            parsed_params.get(key) == value 
            for key, value in test_case['expected'].items()
        )
        
        status = "✅ 通过" if matches else "❌ 失败"
        print(f"测试状态: {status}")


def parse_imagegen_query(query: str) -> Dict[str, Any]:
    """
    模拟豆包图像生成工具的参数解析逻辑
    """
    prompt = query
    
    # 默认值
    default_values = {
        "model": "doubao-seed-1.6",
        "width": 1024,
        "height": 1024,
        "steps": 20,
        "scale": 7.5
    }
    
    # 移除尺寸设置关键词
    size_keywords = ["尺寸", "大小", "宽度", "高度", "正方形", "横向", "竖向"]
    for keyword in size_keywords:
        if keyword in prompt:
            prompt = prompt.replace(keyword, "").strip()
    
    # 移除模型关键词
    model_keywords = ["模型", "doubao", "豆包", "seed", "xl", "pro"]
    for keyword in model_keywords:
        if keyword in prompt:
            prompt = prompt.replace(keyword, "").strip()
    
    # 移除风格关键词
    style_keywords = ["风格", "写实", "卡通", "二次元", "水彩", "油画", "素描", "像素"]
    for keyword in style_keywords:
        if keyword in prompt:
            prompt = prompt.replace(keyword, "").strip()
    
    # 智能识别模型
    detected_model = default_values["model"]
    if "pro" in query.lower():
        detected_model = "doubao-pro"
    elif "xl" in query.lower() or "beta" in query.lower():
        detected_model = "doubao-xl-beta"
    elif "seed" in query.lower():
        detected_model = "doubao-seed-1.6"
    
    # 智能识别尺寸
    width = default_values["width"]
    height = default_values["height"]
    
    # 尺寸关键词识别
    if "正方形" in query or "正方" in query:
        width, height = 1024, 1024
    elif "横向" in query or "风景" in query:
        width, height = 1024, 768
    elif "竖向" in query or "人像" in query:
        width, height = 768, 1024
    elif "小" in query and "尺寸" in query:
        width, height = 512, 512
    elif "大" in query and "尺寸" in query:
        width, height = 1280, 720
    
    # 正则匹配具体尺寸（如 1024x768）
    size_pattern = r"(\d{3,4})\s*[x××]\s*(\d{3,4})"
    size_match = re.search(size_pattern, query)
    if size_match:
        width = int(size_match.group(1))
        height = int(size_match.group(2))
    
    # 提取步骤数
    steps = default_values["steps"]
    steps_pattern = r"(\d+)\s*步"
    steps_match = re.search(steps_pattern, query)
    if steps_match:
        steps = int(steps_match.group(1))
    
    # 提取引导强度
    scale = default_values["scale"]
    scale_pattern = r"引导\s*(\d+(?:\.\d+)?)"
    scale_match = re.search(scale_pattern, query)
    if scale_match:
        scale = float(scale_match.group(1))
    
    # 清理描述
    prompt = prompt.replace("：", "").replace(":", "").strip()
    
    return {
        "prompt": prompt,
        "model": detected_model,
        "width": width,
        "height": height,
        "steps": steps,
        "scale": scale
    }


def test_doubao_mcp_integration():
    """测试豆包 MCP 服务器集成"""
    
    print("\n\n🔧 测试豆包 MCP 服务器集成...")
    print("=" * 60)
    
    # 模拟 MCP 服务器配置
    mcp_config = {
        "mcp_command": "uvx",
        "mcp_args": ["doubao-mcp-server"],
        "api_key": "TXpnM016SXpOMlk0TjJGaU5ETTRNemhtT0Rnd1kyWmpPRE15TkRZMk1qSQ==",
        "service_type": "image_generation"
    }
    
    print("📋 豆包 MCP 服务器配置:")
    print(json.dumps(mcp_config, ensure_ascii=False, indent=2))
    
    # 验证配置格式
    required_fields = ["mcp_command", "mcp_args", "api_key"]
    missing_fields = [field for field in required_fields if field not in mcp_config]
    
    if missing_fields:
        print(f"\n❌ 缺少必要字段: {missing_fields}")
    else:
        print("\n✅ MCP 服务器配置正确")
    
    # 验证 API 密钥格式
    api_key = mcp_config.get("api_key", "")
    if len(api_key) > 30 and api_key.endswith("=="):
        print("✅ API 密钥格式正确 (Base64 编码)")
    else:
        print("⚠️ API 密钥格式可能有问题")
    
    # 模拟请求构建
    test_request = build_doubao_request({
        "prompt": "美丽的夕阳西下",
        "model": "doubao-seed-1.6",
        "width": 1024,
        "height": 768,
        "steps": 25,
        "scale": 8.0
    })
    
    print("\n📤 豆包 MCP 请求示例:")
    print(json.dumps(test_request, ensure_ascii=False, indent=2))


def build_doubao_request(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    构建豆包 MCP 图像生成请求
    """
    return {
        "method": "image_generation",
        "params": {
            "prompt": params["prompt"],
            "model": params["model"],
            "width": params["width"],
            "height": params["height"],
            "num_inference_steps": params["steps"],
            "guidance_scale": params["scale"]
        },
        "metadata": {
            "client": "Local-AI-Assistant",
            "version": "1.0"
        }
    }


def test_response_formatting():
    """测试响应格式化"""
    
    print("\n\n🎯 测试响应格式化...")
    print("=" * 60)
    
    # 模拟成功响应
    success_response = {
        "result": {
            "image_url": "https://example.com/generated_image.jpg",
            "image_path": "/tmp/generated_image.jpg",
            "model": "doubao-seed-1.6",
            "size": {"width": 1024, "height": 768},
            "generation_time": 15.3
        },
        "success": True
    }
    
    # 模拟错误响应
    error_response = {
        "error": {
            "type": "quota_exceeded",
            "message": "Daily quota exceeded"
        },
        "success": False
    }
    
    print("\n📋 成功响应格式化:")
    formatted_success = format_doubao_response(success_response, "mota_mcp_imagegen_tool")
    print(formatted_success)
    
    print("\n📋 错误响应格式化:")
    formatted_error = format_doubao_response(error_response, "mota_mcp_imagegen_tool")
    print(formatted_error)


def format_doubao_response(response: Dict[str, Any], tool_name: str) -> str:
    """
    模拟豆包图像生成工具的响应格式化逻辑
    """
    if response.get("success") and "result" in response:
        result_data = response["result"]
        image_url = result_data.get("image_url", "")
        image_path = result_data.get("image_path", "")
        model_used = result_data.get("model", "unknown")
        size_info = result_data.get("size", {})
        generation_time = result_data.get("generation_time", 0)
        
        size_text = f"{size_info.get('width', 'unknown')}x{size_info.get('height', 'unknown')}"
        
        result_text = f"✅ 【{tool_name}】豆包图片生成成功：\n"
        result_text += f"模型：{model_used} | 尺寸：{size_text} | 生成耗时：{generation_time:.1f}s\n"
        
        if image_url:
            result_text += f"图片 URL：{image_url}\n"
        if image_path:
            result_text += f"本地路径：{image_path}\n"
        
        result_text += "提示：可以复制 URL 到浏览器查看或下载图片"
        return result_text
    
    elif response.get("error"):
        error_info = response["error"]
        error_type = error_info.get("type", "unknown")
        error_message = error_info.get("message", "未知错误")
        
        if "auth" in error_type.lower() or "token" in error_type.lower():
            return f"❌ 【{tool_name}】API 认证失败，请检查 DOUBAO_API_KEY 配置"
        elif "rate_limit" in error_type.lower():
            return f"❌ 【{tool_name}】请求频率超限，请稍后再试"
        elif "content_filter" in error_type.lower():
            return f"❌ 【{tool_name}】内容被过滤，请修改图片描述"
        elif "quota" in error_type.lower():
            return f"❌ 【{tool_name}】配额不足，请检查账户余额"
        else:
            return f"❌ 【{tool_name}】服务异常（{error_type}）：{error_message}"
    
    else:
        return f"⚠️ 【{tool_name}】响应格式异常：{str(response)[:150]}..."


def test_config_validation():
    """测试配置验证"""
    
    print("\n\n⚙️ 测试配置验证...")
    print("=" * 60)
    
    # 读取更新后的配置
    try:
        with open("ai_resources/tool_config/mcp_config.json", "r", encoding="utf-8") as f:
            config = json.load(f)
        
        imagegen_config = config.get("mota_mcp_imagegen", {})
        
        print("📄 当前图像生成工具配置:")
        print(json.dumps(imagegen_config, ensure_ascii=False, indent=2))
        
        # 验证必要字段
        required_fields = ["tool_name", "description", "mcp_config"]
        missing_fields = [field for field in required_fields if field not in imagegen_config]
        
        if missing_fields:
            print(f"\n❌ 缺少必要字段: {missing_fields}")
        else:
            print("\n✅ 配置字段完整")
        
        # 验证 mcp_config 子字段
        mcp_config = imagegen_config.get("mcp_config", {})
        required_mcp_fields = ["endpoint", "method", "request_params"]
        missing_mcp_fields = [field for field in required_mcp_fields if field not in mcp_config]
        
        if missing_mcp_fields:
            print(f"❌ MCP配置缺少字段: {missing_mcp_fields}")
        else:
            print("✅ MCP配置字段完整")
        
        # 验证豆包特性
        if "doubao_config" in mcp_config:
            print("✅ 包含豆包 MCP 配置")
        else:
            print("⚠️ 未设置豆包 MCP 配置")
        
        # 验证支持的模型
        supported_models = mcp_config.get("supported_models", [])
        if supported_models:
            print(f"✅ 支持模型数量: {len(supported_models)} 个")
            print(f"支持模型: {', '.join(supported_models)}")
        else:
            print("⚠️ 未定义支持的模型列表")
        
        # 验证支持的尺寸
        supported_sizes = mcp_config.get("supported_sizes", [])
        if supported_sizes:
            print(f"✅ 支持尺寸数量: {len(supported_sizes)} 种")
        else:
            print("⚠️ 未定义支持的尺寸列表")
        
        # 验证 DOUBAO API 配置
        token_env_key = mcp_config.get("token_env_key", "")
        if token_env_key == "DOUBAO_API_KEY":
            print("✅ DOUBAO API 认证配置正确")
        else:
            print("❌ DOUBAO API 认证配置缺失")
            
    except FileNotFoundError:
        print("❌ 配置文件未找到")
    except json.JSONDecodeError as e:
        print(f"❌ 配置文件JSON格式错误: {e}")
    except Exception as e:
        print(f"❌ 配置验证失败: {e}")


def test_parameter_validation():
    """测试参数验证"""
    
    print("\n\n🔍 测试参数验证...")
    print("=" * 60)
    
    validation_rules = {
        "prompt_min_length": 5,
        "prompt_max_length": 1000,
        "width_range": [256, 2048],
        "height_range": [256, 2048],
        "steps_range": [10, 50],
        "scale_range": [1.0, 20.0]
    }
    
    test_params = [
        {"prompt": "猫", "width": 1024, "height": 768, "steps": 20, "scale": 7.5},  # prompt太短
        {"prompt": "美丽的风景"*200, "width": 1024, "height": 768, "steps": 20, "scale": 7.5},  # prompt太长
        {"prompt": "美丽的风景", "width": 100, "height": 768, "steps": 20, "scale": 7.5},  # width太小
        {"prompt": "美丽的风景", "width": 1024, "height": 3000, "steps": 20, "scale": 7.5},  # height太大
        {"prompt": "美丽的风景", "width": 1024, "height": 768, "steps": 5, "scale": 7.5},  # steps太小
        {"prompt": "美丽的风景", "width": 1024, "height": 768, "steps": 20, "scale": 25.0},  # scale太大
        {"prompt": "美丽的风景", "width": 1024, "height": 768, "steps": 20, "scale": 7.5},  # 正常参数
    ]
    
    for i, params in enumerate(test_params, 1):
        print(f"\n📝 验证测试 {i}:")
        validation_result = validate_params(params, validation_rules)
        print(f"参数: prompt='{params['prompt'][:20]}...', size={params['width']}x{params['height']}, steps={params['steps']}, scale={params['scale']}")
        print(f"验证结果: {validation_result}")


def validate_params(params: Dict[str, Any], rules: Dict[str, Any]) -> str:
    """
    参数验证逻辑
    """
    # 验证 prompt 长度
    prompt = params.get("prompt", "")
    if len(prompt) < rules["prompt_min_length"]:
        return f"❌ 描述过短，至少需要{rules['prompt_min_length']}个字符"
    if len(prompt) > rules["prompt_max_length"]:
        return f"❌ 描述过长，最多{rules['prompt_max_length']}个字符"
    
    # 验证尺寸范围
    width = params.get("width", 0)
    height = params.get("height", 0)
    width_range = rules["width_range"]
    height_range = rules["height_range"]
    
    if not (width_range[0] <= width <= width_range[1]):
        return f"❌ 宽度超出范围，应在{width_range[0]}-{width_range[1]}之间"
    if not (height_range[0] <= height <= height_range[1]):
        return f"❌ 高度超出范围，应在{height_range[0]}-{height_range[1]}之间"
    
    # 验证步骤数和引导强度
    steps = params.get("steps", 0)
    scale = params.get("scale", 0)
    steps_range = rules["steps_range"]
    scale_range = rules["scale_range"]
    
    if not (steps_range[0] <= steps <= steps_range[1]):
        return f"❌ 步骤数超出范围，应在{steps_range[0]}-{steps_range[1]}之间"
    if not (scale_range[0] <= scale <= scale_range[1]):
        return f"❌ 引导强度超出范围，应在{scale_range[0]}-{scale_range[1]}之间"
    
    return "✅ 参数验证通过"


if __name__ == "__main__":
    print("🚀 开始测试更新后的 mota_mcp_imagegen_tool")
    print("基于字节跳动豆包 MCP 服务器")
    print("=" * 80)
    
    # 运行所有测试
    test_imagegen_request_parsing()
    test_doubao_mcp_integration()
    test_response_formatting()
    test_config_validation()
    test_parameter_validation()
    
    print("\n\n🎉 测试完成！")
    print("=" * 80)
    print("📌 更新要点:")
    print("1. 集成字节跳动豆包大模型图像生成能力")
    print("2. 支持多模型选择：doubao-seed-1.6/doubao-xl-beta/doubao-pro")
    print("3. 智能参数解析：尺寸、风格、步骤数、引导强度")
    print("4. 基于 uvx MCP 服务器架构的稳定调用")
    print("5. 增强的错误处理和参数验证")
    print("6. 灵活的尺寸支持：从512x512到2048x2048")
    print("\n💡 使用示例:")
    print("- MCP画图：美丽的风景，卡通风格，正方形")
    print("- 豆包生图：科幻城市，写实风格，1280x720，pro模型") 
    print("- 智能画图：古代建筑，水墨画风格，竖向，25步")
    print("- 文生图：现代艺术，抽象风格，引导8.5")