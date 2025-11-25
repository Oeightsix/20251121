#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试在对话流程中检测新意图的功能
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


def test_intent_interrupt_in_conversation():
    """测试在对话流程中识别新意图"""
    print("=" * 60)
    print("测试：在对话流程中检测新意图")
    print("=" * 60)
    print()

    # 加载脚本
    ast = load_scripts()
    llm = LLMIntentRecognizer(api_key="test_key")
    runtime = DSLRuntime(ast)

    # 模拟用户对话流程
    print("【步骤 1】启动订单查询流程")
    response = runtime.start_intent("ORDER_QUERY")
    print(f"机器人: {response}")
    print(f"是否活跃: {runtime.is_active()}")
    print(f"等待输入: {runtime.waiting_for_input}")
    print()

    # 用户输入订单号
    print("【步骤 2】用户输入订单号: 12345")
    response = runtime.execute_step("12345")
    print(f"机器人: {response}")
    print(f"是否活跃: {runtime.is_active()}")
    print(f"等待输入: {runtime.waiting_for_input}")
    print()

    # 用户选择催单
    print("【步骤 3】用户选择催单: 3")
    response = runtime.execute_step("3")
    print(f"机器人: {response}")
    print(f"是否活跃: {runtime.is_active()}")
    print(f"等待输入: {runtime.waiting_for_input}")
    print()

    # 用户确认加急
    print("【步骤 4】用户确认加急: 是")
    response = runtime.execute_step("是")
    print(f"机器人: {response}")
    print(f"是否活跃: {runtime.is_active()}")
    print(f"等待输入: {runtime.waiting_for_input}")
    print()

    # 关键测试：用户说"你好"
    print("【步骤 5 - 关键测试】用户说: 你好")
    print("期望：识别为新的 GREETING 意图，重置当前流程")
    print()

    # 模拟 main.py 中的意图检测逻辑
    user_input = "你好"
    detected_intent = llm.recognize_intent(user_input)
    print(f"检测到的意图: {detected_intent}")

    # 定义需要中断当前流程的意图
    interrupt_intents = ["GREETING", "ORDER_QUERY", "ORDER_CANCEL", "FAQ", "GOODBYE"]

    # 检查是否应该中断当前流程
    should_interrupt = False
    if detected_intent in interrupt_intents:
        user_lower = user_input.lower().strip()
        clear_intent_keywords = [
            '你好', '您好', 'hello', 'hi', '嗨',
            '查订单', '订单查询', '我的订单',
            '取消订单', '退单', '退款',
            '售后', '退货', '发票',
            '物流追踪', '物流',
            '再见', '拜拜', 'bye'
        ]

        for keyword in clear_intent_keywords:
            if keyword in user_lower:
                should_interrupt = True
                break

    print(f"是否中断当前流程: {should_interrupt}")
    print()

    if should_interrupt:
        print("【结果】中断当前流程，启动新意图")
        runtime.reset()
        response = runtime.start_intent(detected_intent)
        print(f"机器人: {response}")
        print(f"是否活跃: {runtime.is_active()}")
    else:
        print("【结果】继续当前流程")
        response = runtime.execute_step(user_input)
        print(f"机器人: {response}")
        print(f"是否活跃: {runtime.is_active()}")

    print()
    print("=" * 60)
    print("测试完成")
    print("=" * 60)


if __name__ == "__main__":
    test_intent_interrupt_in_conversation()
