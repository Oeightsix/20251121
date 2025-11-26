#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Regression tests derived from earlier manual scripts.
"""

import pytest


def test_faq_with_initial_input(runtime):
    """FAQ should handle the first user reply without extra prompts."""
    prompt = runtime.start_intent("FAQ")
    assert "我可以帮您解答" in prompt
    assert runtime.waiting_for_input

    response = runtime.execute_step("优惠活动")
    assert "当前优惠活动" in response
    assert "祝您购物愉快" in response
    assert not runtime.is_active()


def test_faq_number_selection(runtime):
    """Selecting a FAQ menu item should end conversation with that answer."""
    prompt = runtime.start_intent("FAQ")
    assert "我可以帮您解答" in prompt
    assert runtime.waiting_for_input

    response = runtime.execute_step("1")
    assert "快递时效说明" in response
    assert not runtime.is_active()


def test_order_query_expedited_flow(runtime):
    """Ensure ORDER_QUERY handles nested ASK/LISTEN flow correctly."""
    intro = runtime.start_intent("ORDER_QUERY")
    assert "查询订单信息" in intro
    assert runtime.waiting_for_input

    runtime.execute_step("12345")
    assert runtime.variables.get("order_id") == "12345"
    assert runtime.waiting_for_input

    response = runtime.execute_step("3")
    assert "催单服务" in response
    assert runtime.waiting_for_input

    response = runtime.execute_step("是")
    assert "加急申请已提交" in response
    assert runtime.waiting_for_input


def test_intent_interrupt(runtime, recognizer):
    """Simulate detecting a greeting mid-conversation and restarting flow."""
    runtime.start_intent("ORDER_QUERY")
    assert runtime.is_active()

    user_input = "你好"
    detected_intent = recognizer.recognize_intent(user_input)
    assert detected_intent == "GREETING"

    runtime.reset()
    response = runtime.start_intent(detected_intent, initial_input=user_input)
    assert "欢迎使用智能客服小助手" in response
    assert runtime.waiting_for_input
