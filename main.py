#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
智能客服系统 - 基于 DSL 的多业务场景 Agent

主程序入口，负责：
1. 加载 DSL 脚本
2. 初始化运行时环境
3. 处理用户交互
"""

import os
import sys
import io
from interpreter.dsl_parser import DSLParser, DSLParseError
from interpreter.dsl_runtime import DSLRuntime
from interpreter.llm_intent import LLMIntentRecognizer

# 修复Windows控制台中文输入问题
if sys.platform == 'win32':
    sys.stdin = io.TextIOWrapper(sys.stdin.buffer, encoding='utf-8')
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


def load_scripts(script_dir: str = "scripts") -> dict:
    parser = DSLParser()
    merged_ast = {}
    if not os.path.exists(script_dir):
        print(f"[ERROR] Script directory not found: {script_dir}")
        return merged_ast

    for filename in os.listdir(script_dir):
        if filename.endswith(".dsl"):
            filepath = os.path.join(script_dir, filename)
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    ast = parser.parse(f.read())
                    merged_ast.update(ast)
                    print(f"[INFO] Loaded: {filename} ({len(ast)} intents)")
            except DSLParseError as e:
                print(f"[ERROR] Parse error in {filename}: {e}")
            except Exception as e:
                print(f"[ERROR] Failed to load {filename}: {e}")

    return merged_ast


def print_welcome():
    """打印欢迎信息"""
    print("=" * 60)
    print("       智能客服系统 - DSL Agent")
    print("=" * 60)
    print()
    print("  支持的功能：")
    print("    - 常见问题解答 (FAQ)")
    print("    - 订单查询")
    print("    - 订单取消/退款")
    print("    - 物流追踪")
    print()
    print("  命令：")
    print("    quit  - 退出系统")
    print("    reset        - 重置对话状态")
    print("    debug        - 显示调试信息")
    print()
    print("=" * 60)
    print()


def main():

    api_key = os.environ.get("DOUBAO_API_KEY", "cdd2bfeb-e033-47e4-ae45-87a0f8f123ac")

    # 初始化组件
    print("[INFO] Starting AI Customer Service System...")
    print()

    # 加载脚本
    ast = load_scripts()
    if not ast:
        print("[ERROR] No scripts loaded. Please check the scripts directory.")
        sys.exit(1)

    print(f"[INFO] Total intents loaded: {len(ast)}")
    print(f"[INFO] Available intents: {', '.join(ast.keys())}")
    print()

    # 初始化 LLM 和运行时
    llm = LLMIntentRecognizer(api_key)
    runtime = DSLRuntime(ast)

    # 打印欢迎信息
    print_welcome()

    # 主循环
    while True:
        try:
            # 获取用户输入
            if runtime.is_active():
                prompt = "用户："
            else:
                prompt = "用户："

            user_input = input(prompt).strip()

            # 处理系统命令
            if user_input.lower() in ("exit", "quit", "q"):
                print("\n感谢使用智能客服系统，再见！")
                break

            if user_input.lower() == "reset":
                runtime.reset()
                print("[SYSTEM] 对话状态已重置。")
                continue

            if user_input.lower() == "debug":
                state = runtime.get_state()
                print(f"[DEBUG] State: {state}")
                continue

            if not user_input:
                continue

            # 处理对话
            if runtime.is_active():
                # 在对话流程中，先用规则快速判断是否可能是新意图
                user_lower = user_input.lower().strip()

                # 明确的新意图关键词（不太可能是对当前问题的回答）
                clear_intent_keywords = [
                    '你好', '您好', 'hello', 'hi', '嗨',
                    '查订单', '订单查询', '我的订单', '订单',
                    '取消订单', '取消', '退单', '退款', '退货',
                    '物流追踪', '物流', '快递', '时效', '多久', '几天',
                    '人工', '人工帮助', '客服', '转人工', '人工客服', '真人客服',
                    '再见', '拜拜', 'bye', 'goodbye'
                ]
                cancel_tokens = ["取消", "退货", "退单", "退款", "不想要", "不要了"]
                manual_tokens = ["转人工", "人工客服", "真人客服", "人工帮助", "人工服务", "客服"]

                # 快速规则检测：是否像新意图
                might_be_new_intent = any(keyword in user_lower for keyword in clear_intent_keywords)

                if might_be_new_intent:
                    # 优先处理取消/退款和人工客服，降低 LLM 误判概率
                    if any(tok in user_lower for tok in cancel_tokens):
                        detected_intent = "ORDER_CANCEL"
                    elif any(tok in user_lower for tok in manual_tokens):
                        detected_intent = "MANUAL_SUPPORT"
                    else:
                        # 可能是新意图，调用LLM确认
                        detected_intent = llm.recognize_intent(user_input)
                        # 如果用户明确提到取消/退款，优先切到取消意图
                        if detected_intent == "ORDER_QUERY" and any(tok in user_lower for tok in cancel_tokens):
                            detected_intent = "ORDER_CANCEL"
                        if detected_intent != "MANUAL_SUPPORT" and any(tok in user_lower for tok in manual_tokens):
                            detected_intent = "MANUAL_SUPPORT"
                    print(f"[检测到新意图] → {detected_intent}")
                    runtime.reset()
                    # 将用户输入传递给新意图
                    response = runtime.start_intent(detected_intent, initial_input=user_input)
                else:
                    # 继续当前流程
                    response = runtime.execute_step(user_input)
            else:
                # 如果有待切换脚本，优先处理（例如问候菜单选择后直接衔接）
                pending_intent = runtime.variables.pop('__auto_intent', None)
                if pending_intent:
                    print(f"[SYSTEM] 自动切换到 {pending_intent} 脚本")
                    pref_response = runtime.start_intent(pending_intent)
                    if pref_response:
                        print(f"机器人：{pref_response}")
                        print()
                    # 当前输入直接作为新脚本的第一轮内容
                    response = runtime.execute_step(user_input)
                else:
                    # 切换到新意图前清理旧状态
                    runtime.reset()
                    user_lower = user_input.lower().strip()
                    cancel_tokens = ["取消", "退货", "退单", "退款", "不想要", "不要了"]
                    manual_tokens = ["转人工", "人工客服", "真人客服", "人工帮助", "人工服务", "客服"]

                    # 新对话，先识别意图
                    if any(tok in user_lower for tok in manual_tokens):
                        intent = "MANUAL_SUPPORT"
                    elif any(tok in user_lower for tok in cancel_tokens):
                        intent = "ORDER_CANCEL"
                    else:
                        intent = llm.recognize_intent(user_input)
                    # 如果用户明确提到取消/退款，优先切到取消意图
                    if intent == "ORDER_QUERY" and any(tok in user_lower for tok in ["取消", "退货", "退单", "退款"]):
                        intent = "ORDER_CANCEL"
                    print(f"[识别意图] → {intent}")

                    # 启动对应的意图处理流程，传递用户输入
                    response = runtime.start_intent(intent, initial_input=user_input)

            # 输出机器人回复
            if response:
                print(f"机器人：{response}")
                print()

            # 自动脚本接力（用于问候等脚本跳转）
            while not runtime.is_active():
                auto_intent = runtime.variables.pop('__auto_intent', None)
                if not auto_intent:
                    break
                print(f"[SYSTEM] 自动切换到 {auto_intent} 脚本")
                response = runtime.start_intent(auto_intent)
                if response:
                    print(f"机器人：{response}")
                    print()

        except KeyboardInterrupt:
            print("\n\n[INFO] Interrupted by user. Goodbye!")
            break
        except Exception as e:
            print(f"[ERROR] {e}")
            runtime.reset()


if __name__ == "__main__":
    main()
