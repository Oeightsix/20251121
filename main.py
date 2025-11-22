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
from interpreter.dsl_parser import DSLParser, DSLParseError
from interpreter.dsl_runtime import DSLRuntime
from interpreter.llm_intent import LLMIntentRecognizer


def load_scripts(script_dir: str = "scripts") -> dict:
    """
    加载所有 DSL 脚本文件

    Args:
        script_dir: 脚本目录路径

    Returns:
        合并后的 AST 字典
    """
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
    print("       智能客服系统 - DSL Agent v2.0")
    print("=" * 60)
    print()
    print("  支持的功能：")
    print("    - 常见问题解答 (FAQ)")
    print("    - 订单查询")
    print("    - 订单取消/退款")
    print("    - 物流追踪")
    print()
    print("  命令：")
    print("    exit / quit  - 退出系统")
    print("    reset        - 重置对话状态")
    print("    debug        - 显示调试信息")
    print()
    print("=" * 60)
    print()


def main():
    """主函数"""
    # API 密钥（建议从环境变量读取）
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
                # 在活动的对话流程中，继续执行
                response = runtime.execute_step(user_input)
            else:
                # 新对话，先识别意图
                intent = llm.recognize_intent(user_input)
                print(f"[识别意图] → {intent}")

                # 启动对应的意图处理流程
                response = runtime.start_intent(intent)

            # 输出机器人回复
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
