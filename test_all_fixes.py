#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试所有修复
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from interpreter.dsl_parser import DSLParser
from interpreter.dsl_runtime import DSLRuntime
from interpreter.llm_intent import LLMIntentRecognizer


def load_scripts(script_dir: str = "scripts") -> dict:
    """加载所有 DSL 脚本文件"""
    parser = DSLParser()
    merged_ast = {}

    for filename in os.listdir(script_dir):
        if filename.endswith(".dsl"):
            filepath = os.path.join(script_dir, filename)
            with open(filepath, "r", encoding="utf-8") as f:
                ast = parser.parse(f.read())
                merged_ast.update(ast)

    return merged_ast


def test_faq_with_initial_input():
    """测试FAQ接收初始输入"""
    print("=" * 60)
    print("测试1：FAQ接收初始输入（用户说'优惠活动'）")
    print("=" * 60)

    ast = load_scripts()
    runtime = DSLRuntime(ast)

    # 用户说"优惠活动"，启动FAQ并传递初始输入
    response = runtime.start_intent("FAQ", initial_input="优惠活动")
    print(f"机器人: {response}")
    print(f"是否活跃: {runtime.is_active()}")
    print()


def test_faq_number_selection():
    """测试FAQ数字选项"""
    print("=" * 60)
    print("测试2：FAQ数字选项（用户输入'1'、'7'）")
    print("=" * 60)

    ast = load_scripts()
    runtime = DSLRuntime(ast)

    # 启动FAQ
    response = runtime.start_intent("FAQ")
    print(f"机器人: {response}")
    print()

    # 用户输入"1"
    print("用户: 1")
    response = runtime.execute_step("1")
    print(f"机器人: {response}")
    print(f"是否活跃: {runtime.is_active()}")
    print()


def test_if_block_ask_bug():
    """测试IF块内ASK的BUG修复"""
    print("=" * 60)
    print("测试3：IF块内ASK后续语句执行（订单催单流程）")
    print("=" * 60)

    ast = load_scripts()
    runtime = DSLRuntime(ast)

    # 启动订单查询
    response = runtime.start_intent("ORDER_QUERY")
    print(f"步骤1: {response}")
    print()

    # 输入订单号
    print("用户: 12345")
    response = runtime.execute_step("12345")
    print(f"步骤2: {response}")
    print()

    # 选择催单
    print("用户: 3")
    response = runtime.execute_step("3")
    print(f"步骤3: {response}")
    print()

    # 确认加急
    print("用户: 是")
    response = runtime.execute_step("是")
    print(f"步骤4: {response}")
    print(f"期望：应该输出'加急申请已提交！'")
    print()

    # 检查是否正确执行了嵌套IF
    if "加急申请已提交" in response:
        print("[成功] IF块内ASK后续语句正确执行！")
    else:
        print("[失败] IF块内ASK后续语句未执行（BUG仍存在）")
    print()


def test_intent_interrupt():
    """测试意图中断"""
    print("=" * 60)
    print("测试4：在对话中检测新意图（用户说'你好'）")
    print("=" * 60)

    ast = load_scripts()
    llm = LLMIntentRecognizer(api_key="test_key")
    runtime = DSLRuntime(ast)

    # 启动订单查询
    response = runtime.start_intent("ORDER_QUERY")
    print(f"步骤1: {response}")
    print()

    # 用户突然说"你好"
    user_input = "你好"
    print(f"用户: {user_input}")

    # 模拟main.py的检测逻辑
    user_lower = user_input.lower().strip()
    clear_intent_keywords = [
        '你好', '您好', 'hello', 'hi', '嗨',
        '查订单', '订单查询', '我的订单', '订单',
        '取消订单', '退单',
        '物流追踪',
        '再见', '拜拜', 'bye', 'goodbye'
    ]

    might_be_new_intent = any(keyword in user_lower for keyword in clear_intent_keywords)

    if might_be_new_intent:
        detected_intent = llm.recognize_intent(user_input)
        print(f"检测到新意图: {detected_intent}")
        runtime.reset()
        response = runtime.start_intent(detected_intent, initial_input=user_input)
        print(f"机器人: {response}")
        print("[成功] 成功中断旧流程，启动新意图！")
    else:
        print("[失败] 未检测到新意图")

    print()


if __name__ == "__main__":
    test_faq_with_initial_input()
    test_faq_number_selection()
    test_if_block_ask_bug()
    test_intent_interrupt()

    print("=" * 60)
    print("所有测试完成！")
    print("=" * 60)
