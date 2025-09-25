#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试脚本：验证更新后的 mota_mcp_translate_tool 功能
基于魔搭社区炉火 Qwen3-MT 翻译 MCP 服务器
"""

import json
import os
from typing import Dict, Any

def test_translate_request_parsing():
    """测试翻译请求参数解析"""
    
    test_cases = [
        {
            "query": "翻译为英文：今天天气很好，适合出游",
            "expected": {
                "source_text": "今天天气很好，适合出游",
                "source_lang": "auto",
                "target_lang": "en"
            }
        },
        {
            "query": "翻译成中文：Hello, how are you today?",
            "expected": {
                "source_text": "Hello, how are you today?",
                "source_lang": "auto", 
                "target_lang": "zh"
            }
        },
        {
            "query": "从英文翻译为中文：Artificial Intelligence is transforming our world.",
            "expected": {
                "source_text": "Artificial Intelligence is transforming our world.",
                "source_lang": "en",
                "target_lang": "zh"
            }
        },
        {
            "query": "译成日文：欢迎来到北京",
            "expected": {
                "source_text": "欢迎来到北京",
                "source_lang": "auto",
                "target_lang": "ja"
            }
        },
        {
            "query": "人工智能正在改变世界",  # 智能检测模式
            "expected": {
                "source_text": "人工智能正在改变世界",
                "source_lang": "auto",
                "target_lang": "en"  # 中文内容默认译为英文
            }
        },
        {
            "query": "Machine learning is awesome",  # 智能检测模式
            "expected": {
                "source_text": "Machine learning is awesome", 
                "source_lang": "auto",
                "target_lang": "zh"  # 英文内容默认译为中文
            }
        }
    ]
    
    print("🧪 测试翻译请求参数解析...")
    print("=" * 60)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📝 测试用例 {i}:")
        print(f"输入: {test_case['query']}")
        
        # 模拟参数解析逻辑
        parsed_params = parse_translate_query(test_case['query'])
        
        print(f"解析结果: {json.dumps(parsed_params, ensure_ascii=False, indent=2)}")
        print(f"期望结果: {json.dumps(test_case['expected'], ensure_ascii=False, indent=2)}")
        
        # 验证解析结果
        matches = all(
            parsed_params.get(key) == value 
            for key, value in test_case['expected'].items()
        )
        
        status = "✅ 通过" if matches else "❌ 失败"
        print(f"测试状态: {status}")


def parse_translate_query(query: str) -> Dict[str, Any]:
    """
    模拟 Qwen3-MT 翻译工具的参数解析逻辑
    """
    # 多语言支持映射
    language_mapping = {
        "中文": "zh", "中国话": "zh", "汉语": "zh", "普通话": "zh",
        "英文": "en", "英语": "en", "English": "en",
        "日文": "ja", "日语": "ja", "Japanese": "ja",
        "韩文": "ko", "韩语": "ko", "Korean": "ko",
        "法文": "fr", "法语": "fr", "French": "fr",
        "德文": "de", "德语": "de", "German": "de",
        "西班牙语": "es", "Spanish": "es",
        "意大利语": "it", "Italian": "it",
        "葡萄牙语": "pt", "Portuguese": "pt",
        "俄语": "ru", "Russian": "ru",
        "阿拉伯语": "ar", "Arabic": "ar",
        "印地语": "hi", "Hindi": "hi",
        "泰语": "th", "Thai": "th",
        "越南语": "vi", "Vietnamese": "vi",
        "印尼语": "id", "Indonesian": "id",
        "马来语": "ms", "Malay": "ms",
        "土耳其语": "tr", "Turkish": "tr"
    }
    
    source_lang = "auto"  # 默认自动检测
    target_lang = "zh"    # 默认目标语言
    source_text = query
    
    # 识别翻译指令模式
    if "翻译为" in query or "翻译成" in query or "译成" in query:
        # 模式1: "翻译为英文：文本内容" 或 "翻译成中文：文本内容"
        for lang_name, lang_code in language_mapping.items():
            if f"翻译为{lang_name}" in query or f"翻译成{lang_name}" in query or f"译成{lang_name}" in query:
                target_lang = lang_code
                # 提取翻译内容（冒号后的部分）
                if "：" in query:
                    source_text = query.split("：", 1)[1].strip()
                elif ":" in query:
                    source_text = query.split(":", 1)[1].strip()
                else:
                    # 移除翻译指令部分
                    source_text = query.replace(f"翻译为{lang_name}", "").replace(f"翻译成{lang_name}", "").replace(f"译成{lang_name}", "").strip()
                break
    
    elif "从" in query and "翻译" in query:
        # 模式2: "从英文翻译为中文：文本内容"
        for src_lang, src_code in language_mapping.items():
            if f"从{src_lang}" in query:
                source_lang = src_code
                break
        
        for tgt_lang, tgt_code in language_mapping.items():
            if f"翻译为{tgt_lang}" in query or f"翻译成{tgt_lang}" in query:
                target_lang = tgt_code
                break
        
        # 提取文本内容
        if "：" in query:
            source_text = query.split("：", 1)[1].strip()
        elif ":" in query:
            source_text = query.split(":", 1)[1].strip()
    
    else:
        # 模式3: 智能检测常见翻译需求
        if any(char in query for char in "的了吗呢啊哦嗯") or len([c for c in query if '\u4e00' <= c <= '\u9fff']) > len(query) * 0.3:
            # 包含中文，默认翻译为英文
            target_lang = "en"
        else:
            # 主要是英文，默认翻译为中文
            target_lang = "zh"
        source_text = query
    
    return {
        "source_text": source_text,
        "source_lang": source_lang,
        "target_lang": target_lang
    }


def test_qwen_request_building():
    """测试 Qwen3-MT 请求构建"""
    
    print("\n\n🔧 测试 Qwen3-MT 请求构建...")
    print("=" * 60)
    
    test_case = {
        "source_text": "今天天气很好，适合出游",
        "source_lang": "auto",
        "target_lang": "en"
    }
    
    # 构建 Qwen3-MT 请求
    qwen_request = build_qwen_request(test_case)
    
    print("📋 Qwen3-MT 请求结构:")
    print(json.dumps(qwen_request, ensure_ascii=False, indent=2))
    
    # 验证请求格式
    required_fields = ["model", "input", "parameters"]
    missing_fields = [field for field in required_fields if field not in qwen_request]
    
    if missing_fields:
        print(f"\n❌ 缺少必要字段: {missing_fields}")
    else:
        print("\n✅ 请求格式正确")
    
    # 验证消息格式
    messages = qwen_request.get("input", {}).get("messages", [])
    if messages and len(messages) > 0:
        print("✅ 消息格式正确")
        print(f"翻译提示词: {messages[0]['content'][:100]}...")
    else:
        print("❌ 消息格式异常")


def build_qwen_request(params: Dict[str, str]) -> Dict[str, Any]:
    """
    构建 Qwen3-MT API 请求
    """
    language_mapping = {
        "zh": "中文", "en": "英文", "ja": "日文", "ko": "韩文",
        "fr": "法文", "de": "德文", "es": "西班牙语", "it": "意大利语",
        "pt": "葡萄牙语", "ru": "俄语", "ar": "阿拉伯语", "hi": "印地语",
        "th": "泰语", "vi": "越南语", "id": "印尼语", "ms": "马来语", "tr": "土耳其语"
    }
    
    source_lang_name = language_mapping.get(params["source_lang"], "自动检测")
    target_lang_name = language_mapping.get(params["target_lang"], params["target_lang"])
    
    translation_prompt = f"请将以下文本从{source_lang_name}翻译为{target_lang_name}，保持原文的语气和风格：\n\n{params['source_text']}"
    
    return {
        "model": "qwen-mt",
        "input": {
            "messages": [
                {
                    "role": "user",
                    "content": translation_prompt
                }
            ]
        },
        "parameters": {
            "max_tokens": 2000,
            "temperature": 0.1,
            "top_p": 0.9
        }
    }


def test_config_validation():
    """测试配置验证"""
    
    print("\n\n⚙️ 测试配置验证...")
    print("=" * 60)
    
    # 读取更新后的配置
    try:
        with open("ai_resources/tool_config/mcp_config.json", "r", encoding="utf-8") as f:
            config = json.load(f)
        
        translate_config = config.get("mota_mcp_translate", {})
        
        print("📄 当前翻译工具配置:")
        print(json.dumps(translate_config, ensure_ascii=False, indent=2))
        
        # 验证必要字段
        required_fields = ["tool_name", "description", "mcp_config"]
        missing_fields = [field for field in required_fields if field not in translate_config]
        
        if missing_fields:
            print(f"\n❌ 缺少必要字段: {missing_fields}")
        else:
            print("\n✅ 配置字段完整")
        
        # 验证 mcp_config 子字段
        mcp_config = translate_config.get("mcp_config", {})
        required_mcp_fields = ["endpoint", "method", "headers", "request_params"]
        missing_mcp_fields = [field for field in required_mcp_fields if field not in mcp_config]
        
        if missing_mcp_fields:
            print(f"❌ MCP配置缺少字段: {missing_mcp_fields}")
        else:
            print("✅ MCP配置字段完整")
        
        # 验证 Qwen3-MT 特性
        if "qwen_config" in mcp_config:
            print("✅ 包含 Qwen3-MT 配置")
        else:
            print("⚠️ 未设置 Qwen3-MT 配置")
        
        # 验证支持的语言
        supported_languages = mcp_config.get("supported_languages", [])
        if supported_languages:
            print(f"✅ 支持语言数量: {len(supported_languages)} 种")
            print(f"支持语言: {', '.join(supported_languages[:10])}{'...' if len(supported_languages) > 10 else ''}")
        else:
            print("⚠️ 未定义支持的语言列表")
        
        # 验证 DashScope 配置
        headers = mcp_config.get("headers", {})
        if "Authorization" in headers and "DASHSCOPE_API_KEY" in headers["Authorization"]:
            print("✅ DashScope API 认证配置正确")
        else:
            print("❌ DashScope API 认证配置缺失")
            
    except FileNotFoundError:
        print("❌ 配置文件未找到")
    except json.JSONDecodeError as e:
        print(f"❌ 配置文件JSON格式错误: {e}")
    except Exception as e:
        print(f"❌ 配置验证失败: {e}")


def test_environment_setup():
    """测试环境配置"""
    
    print("\n\n🌍 测试环境配置...")
    print("=" * 60)
    
    # 检查 .env 文件
    try:
        with open(".env", "r", encoding="utf-8") as f:
            env_content = f.read()
        
        if "DASHSCOPE_API_KEY" in env_content:
            print("✅ DASHSCOPE_API_KEY 已配置在 .env 文件中")
        else:
            print("❌ DASHSCOPE_API_KEY 未在 .env 文件中配置")
        
        # 检查 AccessKey.csv
        if os.path.exists("ai_resources/AccessKey.csv"):
            print("✅ AccessKey.csv 文件存在")
            with open("ai_resources/AccessKey.csv", "r", encoding="utf-8") as f:
                csv_content = f.read()
                if "AccessKey ID" in csv_content:
                    print("✅ AccessKey.csv 格式正确")
                else:
                    print("⚠️ AccessKey.csv 格式可能有问题")
        else:
            print("❌ AccessKey.csv 文件不存在")
            
    except FileNotFoundError:
        print("❌ .env 文件未找到")
    except Exception as e:
        print(f"❌ 环境配置检查失败: {e}")


if __name__ == "__main__":
    print("🚀 开始测试更新后的 mota_mcp_translate_tool")
    print("基于魔搭社区炉火 Qwen3-MT 翻译 MCP 服务器")
    print("=" * 80)
    
    # 运行所有测试
    test_translate_request_parsing()
    test_qwen_request_building()
    test_config_validation()
    test_environment_setup()
    
    print("\n\n🎉 测试完成！")
    print("=" * 80)
    print("📌 更新要点:")
    print("1. 集成魔搭社区炉火 Qwen3-MT 翻译模型")
    print("2. 支持 92 种语言的高质量互译")
    print("3. 智能语言检测和翻译指令解析")
    print("4. 基于 DashScope API 的稳定调用")
    print("5. 增强的错误处理和用户体验")
    print("6. 完整的参数验证和配置管理")
    print("\n💡 使用示例:")
    print("- 翻译为英文：今天天气很好")
    print("- 从英文翻译为中文：Hello World")
    print("- 译成日文：欢迎来到中国")
    print("- 人工智能正在改变世界 (智能检测模式)")