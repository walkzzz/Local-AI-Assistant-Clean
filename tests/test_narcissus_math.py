#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
水仙花数数学验证测试
测试目的：验证153是否真的是水仙花数，确认数字分解逻辑
"""

def test_narcissus_math():
    """测试水仙花数的数学计算"""
    print("🔍 水仙花数数学验证测试")
    print("=" * 50)
    
    # 测试153的分解和计算
    num = 153
    print(f"\n📊 测试数字：{num}")
    
    # 方法1：按各位数字分解（正确方法）
    hundreds = num // 100          # 百位数字
    tens = (num // 10) % 10        # 十位数字 
    units = num % 10               # 个位数字
    
    print(f"\n✅ 正确的数字分解：")
    print(f"   百位数字：{hundreds}")
    print(f"   十位数字：{tens}")
    print(f"   个位数字：{units}")
    
    # 计算各位数字的立方和
    correct_sum = hundreds**3 + tens**3 + units**3
    print(f"\n🧮 各位数字立方和计算：")
    print(f"   {hundreds}³ + {tens}³ + {units}³")
    print(f"   = {hundreds**3} + {tens**3} + {units**3}")
    print(f"   = {correct_sum}")
    
    # 判断结果
    is_narcissus = (correct_sum == num)
    print(f"\n🎯 判断结果：")
    print(f"   {correct_sum} == {num} ? {is_narcissus}")
    print(f"   153 {'是' if is_narcissus else '不是'} 水仙花数")
    
    # 方法2：错误的位值分解（用户指出的错误方法）
    print(f"\n❌ 错误的位值分解（用户指出的问题）：")
    wrong_hundreds = 100  # 错误：使用位值而非位数字
    wrong_tens = 50       # 错误：使用位值而非位数字
    wrong_units = 3       # 这个是对的
    
    print(f"   错误分解：{wrong_hundreds}、{wrong_tens}、{wrong_units}")
    wrong_sum = wrong_hundreds**3 + wrong_tens**3 + wrong_units**3
    print(f"   错误计算：{wrong_hundreds}³ + {wrong_tens}³ + {wrong_units}³")
    print(f"   = {wrong_hundreds**3} + {wrong_tens**3} + {wrong_units**3}")
    print(f"   = {wrong_sum}")
    print(f"   {wrong_sum} == {num} ? {wrong_sum == num}")
    
    # 找出所有的3位水仙花数
    print(f"\n🌼 所有3位水仙花数：")
    narcissus_numbers = []
    for n in range(100, 1000):
        h = n // 100
        t = (n // 10) % 10
        u = n % 10
        if h**3 + t**3 + u**3 == n:
            narcissus_numbers.append(n)
            print(f"   {n} = {h}³ + {t}³ + {u}³ = {h**3} + {t**3} + {u**3} = {n}")
    
    print(f"\n✨ 总结：共找到 {len(narcissus_numbers)} 个水仙花数：{narcissus_numbers}")
    
    return is_narcissus, narcissus_numbers

def test_mcp_summary_task():
    """测试MCP摘要任务的处理"""
    print(f"\n\n🔍 MCP摘要任务处理测试")
    print("=" * 50)
    
    # 模拟不同的查询
    test_queries = [
        "MCP摘要：今日新闻内容",
        "MCP摘要：科技发展趋势",
        "请生成一个关于人工智能的摘要",
        "水仙花数代码+水仙花图片"
    ]
    
    for query in test_queries:
        print(f"\n📝 查询：{query}")
        
        # 判断是否为摘要任务
        is_summary = "MCP摘要" in query or "摘要" in query
        is_news = "今日新闻" in query or "新闻" in query
        
        print(f"   是摘要任务：{is_summary}")
        print(f"   是新闻相关：{is_news}")
        
        # 预期的处理结果
        if is_summary and is_news:
            expected = "应该返回今日新闻摘要"
        elif is_summary:
            expected = "应该返回指定内容的摘要"
        else:
            expected = "应该进行多任务检测和处理"
        
        print(f"   预期处理：{expected}")

if __name__ == "__main__":
    # 运行数学验证测试
    is_153_narcissus, all_narcissus = test_narcissus_math()
    
    # 运行MCP摘要任务测试
    test_mcp_summary_task()
    
    print(f"\n\n🎉 测试完成！")
    print(f"153是水仙花数：{is_153_narcissus}")
    print(f"所有水仙花数：{all_narcissus}")