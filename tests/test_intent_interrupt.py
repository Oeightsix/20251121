#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Tests around mid-conversation intent interruptions.
"""

CLEAR_INTENT_KEYWORDS = [
    '你好', '您好', 'hello', 'hi', '嗨',
    '查订单', '订单查询', '我的订单',
    '取消订单', '退单', '退款',
    '物流追踪', '催单',
    '再见', '拜拜', 'bye', 'goodbye'
]


def should_interrupt(user_input: str) -> bool:
    """Emulates the heuristic in main.py for deciding interruptions."""
    user_lower = user_input.lower().strip()
    return any(keyword in user_lower for keyword in CLEAR_INTENT_KEYWORDS)


def test_interrupt_triggers_for_explicit_greeting(runtime, recognizer):
    runtime.start_intent("ORDER_QUERY")
    assert runtime.is_active()

    greeting = "你好"
    assert should_interrupt(greeting)
    detected = recognizer.recognize_intent(greeting)
    assert detected == "GREETING"

    runtime.reset()
    response = runtime.start_intent(detected, initial_input=greeting)
    assert "欢迎使用智能客服小助手" in response
    assert runtime.waiting_for_input


def test_numeric_input_does_not_interrupt(runtime, recognizer):
    runtime.start_intent("ORDER_QUERY")
    assert runtime.waiting_for_input

    response = runtime.execute_step("12345")
    assert runtime.variables.get("order_id") == "12345"
    assert should_interrupt("12345") is False
    assert runtime.is_active()

    # Follow-up keyword should still be interruptible
    farewell = "再见"
    assert should_interrupt(farewell)
    detected = recognizer.recognize_intent(farewell)
    assert detected == "GOODBYE"


def test_manual_support_detection(runtime, recognizer):
    """Manual support keywords should route to MANUAL_SUPPORT intent."""
    intent = recognizer.recognize_intent("我要转人工客服")
    assert intent == "MANUAL_SUPPORT"

    response = runtime.start_intent(intent)
    assert "转接人工客服" in response
    assert not runtime.is_active()
