"""
DSL Integration Tests - 集成测试

测试完整的 DSL 脚本文件的解析、执行和交互流程。
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from interpreter.dsl_parser import DSLParser, DSLParseError
from interpreter.dsl_runtime import DSLRuntime
from interpreter.llm_intent import LLMIntentRecognizer


class TestScriptParsing:
    """测试所有脚本文件的解析"""

    def setup_method(self):
        self.parser = DSLParser()
        self.scripts_dir = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "scripts"
        )

    def test_parse_greeting_script(self):
        """测试解析 greeting.dsl"""
        script_path = os.path.join(self.scripts_dir, "greeting.dsl")
        if os.path.exists(script_path):
            ast = self.parser.parse_file(script_path)
            assert "GREETING" in ast
            assert "GOODBYE" in ast
            # 验证GREETING意图结构
            greeting_actions = ast["GREETING"]
            assert len(greeting_actions) > 0
            # 应该以SAY开始
            assert greeting_actions[0]["type"] == "SAY"

    def test_parse_faq_script(self):
        """测试解析 faq.dsl"""
        script_path = os.path.join(self.scripts_dir, "faq.dsl")
        if os.path.exists(script_path):
            ast = self.parser.parse_file(script_path)
            assert "FAQ" in ast
            faq_actions = ast["FAQ"]
            # 验证包含ASK和LISTEN
            action_types = [a["type"] for a in faq_actions]
            assert "SAY" in action_types
            assert "ASK" in action_types
            assert "LISTEN" in action_types

    def test_parse_order_script(self):
        """测试解析 order.dsl"""
        script_path = os.path.join(self.scripts_dir, "order.dsl")
        if os.path.exists(script_path):
            ast = self.parser.parse_file(script_path)
            assert "ORDER_QUERY" in ast
            assert "ORDER_DETAIL" in ast

    def test_parse_cancel_script(self):
        """测试解析 cancel.dsl"""
        script_path = os.path.join(self.scripts_dir, "cancel.dsl")
        if os.path.exists(script_path):
            ast = self.parser.parse_file(script_path)
            assert "ORDER_CANCEL" in ast
            assert "BATCH_CANCEL" in ast


class TestScriptExecution:
    """测试脚本执行"""

    def setup_method(self):
        self.parser = DSLParser()
        self.scripts_dir = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "scripts"
        )

    def _load_all_scripts(self):
        """加载所有脚本文件"""
        combined_ast = {}
        for script_name in ["greeting.dsl", "faq.dsl", "order.dsl", "cancel.dsl"]:
            script_path = os.path.join(self.scripts_dir, script_name)
            if os.path.exists(script_path):
                ast = self.parser.parse_file(script_path)
                combined_ast.update(ast)
        return combined_ast

    def test_greeting_flow(self):
        """测试问候流程"""
        ast = self._load_all_scripts()
        runtime = DSLRuntime(ast)

        # 启动GREETING意图
        result = runtime.start_intent("GREETING")
        assert "您好" in result or "智能客服" in result
        assert runtime.waiting_for_input

    def test_goodbye_flow(self):
        """测试再见流程"""
        ast = self._load_all_scripts()
        runtime = DSLRuntime(ast)

        result = runtime.start_intent("GOODBYE")
        assert "感谢" in result or "再见" in result
        # GOODBYE应该直接结束，不等待输入
        assert not runtime.is_active()

    def test_order_query_flow(self):
        """测试订单查询流程"""
        ast = self._load_all_scripts()
        runtime = DSLRuntime(ast)

        # 启动订单查询
        result = runtime.start_intent("ORDER_QUERY")
        assert "订单" in result or "查询" in result
        assert runtime.waiting_for_input

        # 第一次输入 - ASK等待后继续到LISTEN
        result = runtime.execute_step("any")  # ASK后的确认
        assert runtime.waiting_for_input  # LISTEN在等待

        # 输入订单号到LISTEN
        result = runtime.execute_step("12345")
        assert "12345" in result or runtime.variables.get("order_id") == "12345"

    def test_order_cancel_flow(self):
        """测试订单取消流程"""
        ast = self._load_all_scripts()
        runtime = DSLRuntime(ast)

        # 启动订单取消
        result = runtime.start_intent("ORDER_CANCEL")
        assert "取消" in result or "订单" in result
        assert runtime.waiting_for_input

    def test_faq_flow(self):
        """测试FAQ流程"""
        ast = self._load_all_scripts()
        runtime = DSLRuntime(ast)

        result = runtime.start_intent("FAQ")
        assert "您好" in result or "智能客服" in result or "帮您" in result
        assert runtime.waiting_for_input


class TestIntentToScriptFlow:
    """测试从意图识别到脚本执行的完整流程"""

    def setup_method(self):
        self.parser = DSLParser()
        self.recognizer = LLMIntentRecognizer(api_key="test_key")
        self.scripts_dir = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "scripts"
        )

    def _load_all_scripts(self):
        """加载所有脚本文件"""
        combined_ast = {}
        for script_name in ["greeting.dsl", "faq.dsl", "order.dsl", "cancel.dsl"]:
            script_path = os.path.join(self.scripts_dir, script_name)
            if os.path.exists(script_path):
                ast = self.parser.parse_file(script_path)
                combined_ast.update(ast)
        return combined_ast

    def test_greeting_intent_to_script(self):
        """测试问候意图到脚本执行"""
        intent = self.recognizer.recognize_intent("你好")
        assert intent == "GREETING"

        ast = self._load_all_scripts()
        runtime = DSLRuntime(ast)
        result = runtime.start_intent(intent)
        assert len(result) > 0

    def test_order_intent_to_script(self):
        """测试订单查询意图到脚本执行"""
        intent = self.recognizer.recognize_intent("查询订单")
        assert intent == "ORDER_QUERY"

        ast = self._load_all_scripts()
        runtime = DSLRuntime(ast)
        result = runtime.start_intent(intent)
        assert "订单" in result

    def test_cancel_intent_to_script(self):
        """测试取消订单意图到脚本执行"""
        intent = self.recognizer.recognize_intent("取消订单")
        assert intent == "ORDER_CANCEL"

        ast = self._load_all_scripts()
        runtime = DSLRuntime(ast)
        result = runtime.start_intent(intent)
        assert "取消" in result

    def test_faq_intent_to_script(self):
        """测试FAQ意图到脚本执行"""
        intent = self.recognizer.recognize_intent("快递多久到")
        assert intent == "FAQ"

        ast = self._load_all_scripts()
        runtime = DSLRuntime(ast)
        result = runtime.start_intent(intent)
        assert len(result) > 0

    def test_goodbye_intent_to_script(self):
        """测试再见意图到脚本执行"""
        intent = self.recognizer.recognize_intent("再见")
        assert intent == "GOODBYE"

        ast = self._load_all_scripts()
        runtime = DSLRuntime(ast)
        result = runtime.start_intent(intent)
        assert "感谢" in result or "再见" in result


class TestConversationFlow:
    """测试完整对话流程"""

    def setup_method(self):
        self.parser = DSLParser()
        self.scripts_dir = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "scripts"
        )

    def _load_all_scripts(self):
        """加载所有脚本文件"""
        combined_ast = {}
        for script_name in ["greeting.dsl", "faq.dsl", "order.dsl", "cancel.dsl"]:
            script_path = os.path.join(self.scripts_dir, script_name)
            if os.path.exists(script_path):
                ast = self.parser.parse_file(script_path)
                combined_ast.update(ast)
        return combined_ast

    def test_complete_order_query_conversation(self):
        """测试完整的订单查询对话"""
        ast = self._load_all_scripts()
        runtime = DSLRuntime(ast)

        # 1. 开始订单查询 - SAY后ASK等待
        result = runtime.start_intent("ORDER_QUERY")
        assert runtime.waiting_for_input

        # 2. ASK后响应，继续到LISTEN
        result = runtime.execute_step("continue")
        assert runtime.waiting_for_input  # LISTEN等待

        # 3. 输入订单号到LISTEN
        result = runtime.execute_step("12345")
        # 订单号存储并继续执行到下一个ASK
        assert runtime.variables.get("order_id") == "12345"

    def test_complete_greeting_conversation(self):
        """测试完整的问候对话"""
        ast = self._load_all_scripts()
        runtime = DSLRuntime(ast)

        # 1. 开始问候 - 多个SAY后ASK等待
        result = runtime.start_intent("GREETING")
        assert runtime.waiting_for_input

        # 2. ASK后响应，继续到LISTEN
        result = runtime.execute_step("continue")
        assert runtime.waiting_for_input  # LISTEN等待

        # 3. 输入选择到LISTEN
        result = runtime.execute_step("1")  # 选择FAQ
        # 应该结束当前意图
        assert not runtime.is_active()


class TestEdgeCases:
    """边界情况测试"""

    def setup_method(self):
        self.parser = DSLParser()

    def test_empty_input(self):
        """测试空输入处理"""
        ast = {
            "TEST": [
                {"type": "LISTEN", "var": "input"},
                {
                    "type": "IF",
                    "condition": {
                        "op": "==",
                        "left": {"type": "VAR", "name": "input"},
                        "right": {"type": "STRING", "value": ""}
                    },
                    "then": [{"type": "SAY", "text": "输入不能为空"}],
                    "elif": [],
                    "else": None
                },
                {"type": "END", "text": "Done"}
            ]
        }
        runtime = DSLRuntime(ast)
        runtime.start_intent("TEST")
        result = runtime.execute_step("")
        assert "输入不能为空" in result

    def test_special_characters_in_input(self):
        """测试特殊字符输入"""
        ast = {
            "TEST": [
                {"type": "LISTEN", "var": "input"},
                {"type": "SAY", "text": "您输入了: $input"},
                {"type": "END", "text": "Done"}
            ]
        }
        runtime = DSLRuntime(ast)
        runtime.start_intent("TEST")
        result = runtime.execute_step("Hello! @#$%")
        assert "Hello! @#$%" in result

    def test_chinese_input(self):
        """测试中文输入"""
        ast = {
            "TEST": [
                {"type": "LISTEN", "var": "input"},
                {"type": "SAY", "text": "您输入了: $input"},
                {"type": "END", "text": "Done"}
            ]
        }
        runtime = DSLRuntime(ast)
        runtime.start_intent("TEST")
        result = runtime.execute_step("你好，世界！")
        assert "你好，世界！" in result

    def test_nested_conditions(self):
        """测试嵌套条件"""
        ast = {
            "TEST": [
                {"type": "SET", "var": "a", "value": {"type": "STRING", "value": "1"}},
                {"type": "SET", "var": "b", "value": {"type": "STRING", "value": "2"}},
                {
                    "type": "IF",
                    "condition": {
                        "op": "==",
                        "left": {"type": "VAR", "name": "a"},
                        "right": {"type": "STRING", "value": "1"}
                    },
                    "then": [
                        {
                            "type": "IF",
                            "condition": {
                                "op": "==",
                                "left": {"type": "VAR", "name": "b"},
                                "right": {"type": "STRING", "value": "2"}
                            },
                            "then": [{"type": "SAY", "text": "Both conditions met"}],
                            "elif": [],
                            "else": None
                        }
                    ],
                    "elif": [],
                    "else": None
                },
                {"type": "END", "text": "Done"}
            ]
        }
        runtime = DSLRuntime(ast)
        result = runtime.start_intent("TEST")
        assert "Both conditions met" in result


class TestParserEdgeCases:
    """解析器边界情况测试"""

    def setup_method(self):
        self.parser = DSLParser()

    def test_multiline_string(self):
        """测试包含换行符的字符串"""
        dsl = '''
        INTENT "TEST" {
            SAY "Line 1\\nLine 2\\nLine 3"
            END "Done"
        }
        '''
        ast = self.parser.parse(dsl)
        assert "TEST" in ast
        assert "\n" in ast["TEST"][0]["text"]

    def test_single_quotes_string(self):
        """测试单引号字符串"""
        dsl = """
        INTENT "TEST" {
            SAY 'Hello World'
            END "Done"
        }
        """
        ast = self.parser.parse(dsl)
        assert ast["TEST"][0]["text"] == "Hello World"

    def test_multiple_comments(self):
        """测试多行注释"""
        dsl = '''
        # Comment 1
        # Comment 2
        INTENT "TEST" {
            # Comment inside
            SAY "Hello"
            # Another comment
            END "Done"
        }
        # Comment after
        '''
        ast = self.parser.parse(dsl)
        assert "TEST" in ast
        assert len(ast["TEST"]) == 2

    def test_empty_intent(self):
        """测试空意图（只有END）"""
        dsl = '''
        INTENT "EMPTY" {
            END "Immediately done"
        }
        '''
        ast = self.parser.parse(dsl)
        assert "EMPTY" in ast
        assert len(ast["EMPTY"]) == 1
        assert ast["EMPTY"][0]["type"] == "END"

    def test_deeply_nested_if(self):
        """测试深度嵌套的IF"""
        dsl = '''
        INTENT "NESTED" {
            IF $a == "1" {
                IF $b == "2" {
                    IF $c == "3" {
                        SAY "Deep nesting"
                    }
                }
            }
            END "Done"
        }
        '''
        ast = self.parser.parse(dsl)
        assert "NESTED" in ast
        # 验证嵌套结构
        if_stmt = ast["NESTED"][0]
        assert if_stmt["type"] == "IF"
        nested_if = if_stmt["then"][0]
        assert nested_if["type"] == "IF"


class TestRuntimeEdgeCases:
    """运行时边界情况测试"""

    def test_undefined_variable_in_say(self):
        """测试SAY中未定义的变量"""
        ast = {
            "TEST": [
                {"type": "SAY", "text": "Value: $undefined_var"},
                {"type": "END", "text": "Done"}
            ]
        }
        runtime = DSLRuntime(ast)
        result = runtime.start_intent("TEST")
        # 未定义的变量应保持原样
        assert "$undefined_var" in result

    def test_multiple_goto_jumps(self):
        """测试多次GOTO跳转"""
        ast = {
            "TEST": [
                {"type": "SET", "var": "count", "value": {"type": "NUMBER", "value": 0}},
                {"type": "LABEL", "name": "loop"},
                {"type": "SAY", "text": "Count: $count"},
                {"type": "SET", "var": "count", "value": {"type": "NUMBER", "value": 1}},
                # 第二次不再跳转
                {
                    "type": "IF",
                    "condition": {
                        "op": "==",
                        "left": {"type": "VAR", "name": "count"},
                        "right": {"type": "NUMBER", "value": 0}
                    },
                    "then": [{"type": "GOTO", "label": "loop"}],
                    "elif": [],
                    "else": None
                },
                {"type": "END", "text": "Done"}
            ]
        }
        runtime = DSLRuntime(ast)
        result = runtime.start_intent("TEST")
        # 应该不会无限循环
        assert "Done" in result

    def test_case_insensitive_contains(self):
        """测试CONTAINS忽略大小写"""
        ast = {
            "TEST": [
                {"type": "SET", "var": "text", "value": {"type": "STRING", "value": "Hello World"}},
                {
                    "type": "IF",
                    "condition": {
                        "op": "CONTAINS",
                        "left": {"type": "VAR", "name": "text"},
                        "right": {"type": "STRING", "value": "HELLO"}
                    },
                    "then": [{"type": "SAY", "text": "Contains HELLO"}],
                    "elif": [],
                    "else": None
                },
                {"type": "END", "text": "Done"}
            ]
        }
        runtime = DSLRuntime(ast)
        result = runtime.start_intent("TEST")
        assert "Contains HELLO" in result


# 向后兼容测试
def test_integration_basic():
    """基本集成测试 - 只用LISTEN的版本"""
    parser = DSLParser()
    # 使用LISTEN来提问和获取输入（不用ASK+LISTEN组合）
    dsl = '''
    INTENT "DEMO" {
        SAY "Welcome"
        SAY "What is your name?"
        LISTEN $name
        SAY "Hello, $name!"
        END "Goodbye"
    }
    '''
    ast = parser.parse(dsl)
    runtime = DSLRuntime(ast)

    # 启动 - SAY执行后LISTEN等待
    result = runtime.start_intent("DEMO")
    assert "Welcome" in result
    assert "What is your name?" in result
    assert runtime.waiting_for_input

    # 输入名字到LISTEN
    result = runtime.execute_step("Alice")
    assert runtime.variables.get("name") == "Alice"
    assert "Hello, Alice!" in result
    assert "Goodbye" in result
    assert not runtime.is_active()


def test_integration_ask_listen_combo():
    """测试ASK+LISTEN组合的实际行为"""
    parser = DSLParser()
    dsl = '''
    INTENT "DEMO" {
        ASK "Enter name:"
        LISTEN $name
        SAY "Hello, $name!"
        END "Done"
    }
    '''
    ast = parser.parse(dsl)
    runtime = DSLRuntime(ast)

    # 启动 - ASK等待输入
    result = runtime.start_intent("DEMO")
    assert "Enter name:" in result
    assert runtime.waiting_for_input

    # ASK后用户输入，继续执行到LISTEN
    result = runtime.execute_step("any response")
    assert runtime.waiting_for_input  # LISTEN现在等待

    # LISTEN获取实际输入
    result = runtime.execute_step("Alice")
    assert runtime.variables.get("name") == "Alice"
    assert "Hello, Alice!" in result


def test_integration_basic_listen():
    """测试LISTEN单独使用"""
    parser = DSLParser()
    dsl = '''
    INTENT "DEMO2" {
        SAY "Please enter:"
        LISTEN $input
        SAY "You entered: $input"
        END "Done"
    }
    '''
    ast = parser.parse(dsl)
    runtime = DSLRuntime(ast)

    # 启动
    result = runtime.start_intent("DEMO2")
    assert "Please enter:" in result
    assert runtime.waiting_for_input

    # 输入
    result = runtime.execute_step("TestInput")
    assert runtime.variables.get("input") == "TestInput"
    assert "You entered: TestInput" in result
