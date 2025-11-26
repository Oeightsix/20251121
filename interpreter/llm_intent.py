"""
LLM Intent Recognizer - 基于大语言模型的意图识别模块

使用豆包 (Doubao) API 对用户自然语言输入进行意图分类。
支持的意图：
- greeting: 打招呼/问候
- faq: 常见问题咨询
- order: 订单查询
- cancel: 订单取消
- goodbye: 结束对话
"""

import requests
import json
from typing import Optional


class LLMIntentRecognizer:
    """
    负责调用豆包 API 识别用户意图的模块。
    自动处理错误返回，防止 KeyError: 'choices'
    """

    # 意图映射表：LLM 返回值 -> DSL 定义的意图名称
    INTENT_MAP = {
        "greeting": "GREETING",
        "hello": "GREETING",
        "hi": "GREETING",
        "faq": "FAQ",
        "question": "FAQ",
        "order": "ORDER_QUERY",
        "query": "ORDER_QUERY",
        "cancel": "ORDER_CANCEL",
        "refund": "ORDER_CANCEL",
        "goodbye": "GOODBYE",
        "bye": "GOODBYE",
        "exit": "GOODBYE",
        "manual": "MANUAL_SUPPORT",
        "agent": "MANUAL_SUPPORT",
        "human": "MANUAL_SUPPORT",
    }

    # 支持的意图列表（用于 LLM prompt）
    SUPPORTED_INTENTS = ["greeting", "faq", "order", "cancel", "goodbye"]

    def __init__(self, api_key: str, model: str = "doubao-1-5-lite-32k-250115"):
        self.api_key = api_key
        self.model = model
        self.url = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"

    def recognize_intent(self, text: str) -> str:
        """
        调用豆包 LLM 识别用户意图。

        Args:
            text: 用户输入的文本

        Returns:
            识别到的意图名称（DSL 格式）
        """
        # 首先尝试规则匹配（快速响应常见情况）
        rule_result = self._rule_based_recognition(text)
        if rule_result:
            return rule_result

        # 规则未匹配，调用 LLM
        return self._llm_recognition(text)

    def _rule_based_recognition(self, text: str) -> Optional[str]:
        """
        基于规则的快速意图识别（不调用 API）

        Args:
            text: 用户输入文本

        Returns:
            识别到的意图，或 None 表示需要 LLM 识别
        """
        text_lower = text.lower().strip()
        print(f"[DEBUG] Rule recognition input: {repr(text_lower)}")

        # 打招呼
        greetings = ['你好', '您好', 'hello', 'hi', '嗨', '早上好', '下午好', '晚上好',
                     '在吗', '你是谁', '你能做什么', '能干什么', '有什么功能']
        for g in greetings:
            if g in text_lower:
                print(f"[DEBUG] Matched GREETING with keyword: {g}")
                return "GREETING"

        # 再见
        goodbyes = ['再见', '拜拜', 'bye', 'goodbye', '结束', '退出', '没有了', '不用了谢谢']
        for g in goodbyes:
            if g in text_lower:
                print(f"[DEBUG] Matched GOODBYE with keyword: {g}")
                return "GOODBYE"

        # 人工客服
        manual_keywords = ['人工', '客服', '转人工', '人工帮助', '真人']
        for k in manual_keywords:
            if k in text_lower:
                print(f"[DEBUG] Matched MANUAL_SUPPORT with keyword: {k}")
                return "MANUAL_SUPPORT"

        # ȡ������ - ��ֹ��ȡ�������������ѯ�ؼ���
        cancel_keywords = ['取消订单', '退货', '退单', '我要退', '取消', '退款']
        for k in cancel_keywords:
            if k in text_lower:
                print(f"[DEBUG] Matched ORDER_CANCEL with keyword: {k}")
                return "ORDER_CANCEL"

        # ������ѯ�����ȼ���ߣ�����FAQ֮ǰ��
        order_keywords = ['查询订单', '订单查询', '查询物流', '我的订单', '物流状态', '订单', '物流']
        for k in order_keywords:
            if k in text_lower:
                print(f"[DEBUG] Matched ORDER_QUERY with keyword: {k}")
                return "ORDER_QUERY"

        # FAQ 相关关键词
        faq_keywords = ['快递', '时效', '多久', '几天', '售后', '退货', '发票', '支付',
                        '会员', '积分', '优惠', '折扣', '怎么', '如何', '什么']
        for k in faq_keywords:
            if k in text_lower:
                print(f"[DEBUG] Matched FAQ with keyword: {k}")
                return "FAQ"

        print(f"[DEBUG] No rule matched, will use LLM")
        return None

    def _llm_recognition(self, text: str) -> str:
        """
        调用 LLM API 进行意图识别

        Args:
            text: 用户输入文本

        Returns:
            识别到的意图名称（DSL 格式）
        """
        system_prompt = """你是一个智能客服意图分类器。根据用户输入，判断用户意图并只返回以下类别之一：

- greeting: 打招呼、问候、询问机器人功能
- faq: 咨询常见问题（快递、时效、售后、发票、支付、会员等）
- order: 查询订单、查看物流
- cancel: 取消订单、申请退款
- goodbye: 结束对话、告别

只返回类别名称，不要解释。如果无法判断，返回 faq。"""

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text}
            ],
            "temperature": 0,
            "max_tokens": 20
        }

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }

        try:
            response = requests.post(self.url, headers=headers, json=payload, timeout=10)
            data = response.json()

            # 错误检查
            if "error" in data:
                print(f"[WARNING] LLM API error: {data['error']}")
                return self._fallback_intent(text)

            if "choices" not in data:
                print(f"[WARNING] LLM response missing 'choices': {data}")
                return self._fallback_intent(text)

            content = data["choices"][0]["message"]["content"].strip().lower()

            # 映射到 DSL 意图名称
            mapped_intent = self.INTENT_MAP.get(content, content.upper())

            # 验证意图是否有效
            if mapped_intent not in ["GREETING", "FAQ", "ORDER_QUERY", "ORDER_CANCEL", "GOODBYE", "MANUAL_SUPPORT"]:
                return "FAQ"  # 默认返回 FAQ

            return mapped_intent

        except requests.exceptions.Timeout:
            print("[WARNING] LLM API timeout, using fallback")
            return self._fallback_intent(text)
        except requests.exceptions.RequestException as e:
            print(f"[WARNING] LLM API request failed: {e}")
            return self._fallback_intent(text)
        except (json.JSONDecodeError, KeyError, IndexError) as e:
            print(f"[WARNING] LLM response parse error: {e}")
            return self._fallback_intent(text)

    def _fallback_intent(self, text: str) -> str:
        """
        回退意图识别（当 LLM 不可用时）

        Args:
            text: 用户输入文本

        Returns:
            回退的意图名称
        """
        # 使用简单规则进行回退
        text_lower = text.lower()

        if any(kw in text_lower for kw in ['订单', '快递', '物流']):
            return "ORDER_QUERY"
        elif any(kw in text_lower for kw in ['取消', '退']):
            return "ORDER_CANCEL"
        else:
            return "FAQ"

    def get_available_intents(self) -> list:
        """获取支持的意图列表"""
        return list(set(self.INTENT_MAP.values()))


if __name__ == "__main__":
    # 手动测试
    llm = LLMIntentRecognizer(api_key="YOUR_KEY")

    test_cases = [
        "你好",
        "我想查订单",
        "取消订单",
        "快递几天到",
        "再见",
    ]

    for text in test_cases:
        result = llm._rule_based_recognition(text)
        print(f"'{text}' -> {result}")
