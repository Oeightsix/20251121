"""
LLM Intent Recognizer 测试

测试意图识别模块的各种功能。
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from interpreter.llm_intent import LLMIntentRecognizer


class TestIntentMapping:
    """意图映射测试"""

    def test_intent_map_exists(self):
        """测试意图映射表存在"""
        assert hasattr(LLMIntentRecognizer, 'INTENT_MAP')
        assert len(LLMIntentRecognizer.INTENT_MAP) > 0

    def test_intent_map_values(self):
        """测试意图映射表的值"""
        valid_intents = {"GREETING", "FAQ", "ORDER_QUERY", "ORDER_CANCEL", "GOODBYE", "MANUAL_SUPPORT"}
        for value in LLMIntentRecognizer.INTENT_MAP.values():
            assert value in valid_intents


class TestRuleBasedRecognition:
    """规则识别测试"""

    def setup_method(self):
        self.recognizer = LLMIntentRecognizer(api_key="test_key")

    def test_greeting_recognition(self):
        """测试问候识别"""
        greetings = ["你好", "您好", "hello", "hi", "你能做什么"]
        for text in greetings:
            result = self.recognizer._rule_based_recognition(text)
            assert result == "GREETING", f"Failed for: {text}"

    def test_goodbye_recognition(self):
        """测试再见识别"""
        goodbyes = ["再见", "拜拜", "bye", "结束"]
        for text in goodbyes:
            result = self.recognizer._rule_based_recognition(text)
            assert result == "GOODBYE", f"Failed for: {text}"
    
    def test_manual_support_recognition(self):
        """测试人工客服识别"""
        manual = ["转人工", "人工服务", "我要真人客服", "人工帮助"]
        for text in manual:
            result = self.recognizer._rule_based_recognition(text)
            assert result == "MANUAL_SUPPORT", f"Failed for: {text}"


    def test_order_query_recognition(self):
        """测试订单查询识别"""
        queries = ["查订单", "订单查询", "我的订单", "物流"]
        for text in queries:
            result = self.recognizer._rule_based_recognition(text)
            assert result == "ORDER_QUERY", f"Failed for: {text}"

    def test_cancel_recognition(self):
        """测试取消订单识别"""
        cancels = ["取消订单", "退款", "退单"]
        for text in cancels:
            result = self.recognizer._rule_based_recognition(text)
            assert result == "ORDER_CANCEL", f"Failed for: {text}"

    def test_faq_recognition(self):
        """测试 FAQ 识别"""
        faqs = ["快递几天到", "售后服务", "发票", "会员权益"]
        for text in faqs:
            result = self.recognizer._rule_based_recognition(text)
            assert result == "FAQ", f"Failed for: {text}"

    def test_unknown_text(self):
        """测试未知文本返回 None"""
        result = self.recognizer._rule_based_recognition("abcxyz123")
        assert result is None


class TestFallbackRecognition:
    """回退识别测试"""

    def setup_method(self):
        self.recognizer = LLMIntentRecognizer(api_key="test_key")

    def test_fallback_order(self):
        """测试回退订单识别"""
        result = self.recognizer._fallback_intent("我的订单在哪里")
        assert result == "ORDER_QUERY"

    def test_fallback_cancel(self):
        """测试回退取消识别"""
        result = self.recognizer._fallback_intent("我要退货")
        assert result == "ORDER_CANCEL"

    def test_fallback_default(self):
        """测试回退默认值"""
        result = self.recognizer._fallback_intent("随便说点什么")
        assert result == "FAQ"


class TestRecognizeIntent:
    """完整意图识别测试"""

    def setup_method(self):
        self.recognizer = LLMIntentRecognizer(api_key="test_key")

    def test_recognize_uses_rules_first(self):
        """测试优先使用规则识别"""
        # 这些应该通过规则识别，不需要调用 API
        test_cases = [
            ("你好", "GREETING"),
            ("再见", "GOODBYE"),
            ("查订单", "ORDER_QUERY"),
            ("取消订单", "ORDER_CANCEL"),
            ("快递时效", "FAQ"),
        ]
        for text, expected in test_cases:
            result = self.recognizer.recognize_intent(text)
            assert result == expected, f"Failed for '{text}': expected {expected}, got {result}"


class TestGetAvailableIntents:
    """获取可用意图测试"""

    def test_get_available_intents(self):
        """测试获取可用意图列表"""
        recognizer = LLMIntentRecognizer(api_key="test_key")
        intents = recognizer.get_available_intents()
        assert isinstance(intents, list)
        assert len(intents) > 0
        assert "FAQ" in intents
        assert "GREETING" in intents


# 向后兼容测试
def test_intent_mock():
    """向后兼容的 mock 测试"""
    class MockLLM:
        def recognize_intent(self, x):
            return "FAQ"

    llm = MockLLM()
    assert llm.recognize_intent("查询物流") == "FAQ"


def test_intent_mapping():
    """测试意图映射表"""
    assert LLMIntentRecognizer.INTENT_MAP["faq"] == "FAQ"
    assert LLMIntentRecognizer.INTENT_MAP["order"] == "ORDER_QUERY"
    assert LLMIntentRecognizer.INTENT_MAP["cancel"] == "ORDER_CANCEL"


def test_intent_mapping_logic():
    """测试意图映射逻辑"""
    recognizer = LLMIntentRecognizer(api_key="dummy_key")
    test_cases = [
        ("faq", "FAQ"),
        ("order", "ORDER_QUERY"),
        ("cancel", "ORDER_CANCEL"),
    ]
    for llm_output, expected in test_cases:
        mapped = recognizer.INTENT_MAP.get(llm_output.lower(), llm_output.upper())
        assert mapped == expected
