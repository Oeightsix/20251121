"""
DSL Runtime 测试

测试运行时引擎对各种 DSL 指令的执行能力。
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from interpreter.dsl_runtime import DSLRuntime, DSLRuntimeError


class TestBasicActions:
    """基本动作测试"""

    def test_say_action(self):
        """测试 SAY 动作"""
        ast = {
            "TEST": [
                {"type": "SAY", "text": "Hello World"},
                {"type": "END", "text": "Goodbye"}
            ]
        }
        runtime = DSLRuntime(ast)
        result = runtime.start_intent("TEST")
        assert "Hello World" in result
        assert "Goodbye" in result

    def test_ask_action(self):
        """测试 ASK 动作"""
        ast = {
            "TEST": [
                {"type": "ASK", "text": "What is your name?"},
                {"type": "END", "text": "Goodbye"}
            ]
        }
        runtime = DSLRuntime(ast)
        result = runtime.start_intent("TEST")
        assert "What is your name?" in result
        assert runtime.waiting_for_input

    def test_listen_action(self):
        """测试 LISTEN 动作"""
        ast = {
            "TEST": [
                {"type": "SAY", "text": "Please enter:"},
                {"type": "LISTEN", "var": "input"},
                {"type": "SAY", "text": "You entered: $input"},
                {"type": "END", "text": "Done"}
            ]
        }
        runtime = DSLRuntime(ast)
        runtime.start_intent("TEST")
        assert runtime.waiting_for_input

        result = runtime.execute_step("test value")
        assert "test value" in result
        assert runtime.variables["input"] == "test value"

    def test_end_action(self):
        """测试 END 动作"""
        ast = {
            "TEST": [
                {"type": "END", "text": "Conversation ended"}
            ]
        }
        runtime = DSLRuntime(ast)
        result = runtime.start_intent("TEST")
        assert "Conversation ended" in result
        assert not runtime.is_active()


class TestVariables:
    """变量测试"""

    def test_set_variable(self):
        """测试设置变量"""
        ast = {
            "TEST": [
                {"type": "SET", "var": "name", "value": {"type": "STRING", "value": "Alice"}},
                {"type": "SAY", "text": "Hello $name"},
                {"type": "END", "text": "Done"}
            ]
        }
        runtime = DSLRuntime(ast)
        result = runtime.start_intent("TEST")
        assert "Hello Alice" in result
        assert runtime.variables["name"] == "Alice"

    def test_variable_interpolation(self):
        """测试变量插值"""
        ast = {
            "TEST": [
                {"type": "SET", "var": "x", "value": {"type": "NUMBER", "value": 42}},
                {"type": "SAY", "text": "Value is $x"},
                {"type": "END", "text": "Done"}
            ]
        }
        runtime = DSLRuntime(ast)
        result = runtime.start_intent("TEST")
        assert "Value is 42" in result

    def test_user_input_stored(self):
        """测试用户输入存储"""
        ast = {
            "TEST": [
                {"type": "LISTEN", "var": "name"},
                {"type": "SAY", "text": "Hello $name"},
                {"type": "END", "text": "Done"}
            ]
        }
        runtime = DSLRuntime(ast)
        runtime.start_intent("TEST")  # This starts LISTEN and waits
        runtime.execute_step("John")  # User provides input
        assert runtime.variables["name"] == "John"


class TestConditionals:
    """条件语句测试"""

    def test_if_true(self):
        """测试 IF 条件为真"""
        ast = {
            "TEST": [
                {"type": "SET", "var": "flag", "value": {"type": "STRING", "value": "yes"}},
                {
                    "type": "IF",
                    "condition": {
                        "op": "==",
                        "left": {"type": "VAR", "name": "flag"},
                        "right": {"type": "STRING", "value": "yes"}
                    },
                    "then": [{"type": "SAY", "text": "Flag is yes"}],
                    "elif": [],
                    "else": None
                },
                {"type": "END", "text": "Done"}
            ]
        }
        runtime = DSLRuntime(ast)
        result = runtime.start_intent("TEST")
        assert "Flag is yes" in result

    def test_if_false_else(self):
        """测试 IF 条件为假时执行 ELSE"""
        ast = {
            "TEST": [
                {"type": "SET", "var": "flag", "value": {"type": "STRING", "value": "no"}},
                {
                    "type": "IF",
                    "condition": {
                        "op": "==",
                        "left": {"type": "VAR", "name": "flag"},
                        "right": {"type": "STRING", "value": "yes"}
                    },
                    "then": [{"type": "SAY", "text": "Flag is yes"}],
                    "elif": [],
                    "else": [{"type": "SAY", "text": "Flag is not yes"}]
                },
                {"type": "END", "text": "Done"}
            ]
        }
        runtime = DSLRuntime(ast)
        result = runtime.start_intent("TEST")
        assert "Flag is not yes" in result

    def test_contains_condition(self):
        """测试 CONTAINS 条件"""
        ast = {
            "TEST": [
                {"type": "SET", "var": "text", "value": {"type": "STRING", "value": "Hello World"}},
                {
                    "type": "IF",
                    "condition": {
                        "op": "CONTAINS",
                        "left": {"type": "VAR", "name": "text"},
                        "right": {"type": "STRING", "value": "World"}
                    },
                    "then": [{"type": "SAY", "text": "Contains World"}],
                    "elif": [],
                    "else": None
                },
                {"type": "END", "text": "Done"}
            ]
        }
        runtime = DSLRuntime(ast)
        result = runtime.start_intent("TEST")
        assert "Contains World" in result

    def test_and_condition(self):
        """测试 AND 条件"""
        ast = {
            "TEST": [
                {"type": "SET", "var": "a", "value": {"type": "STRING", "value": "1"}},
                {"type": "SET", "var": "b", "value": {"type": "STRING", "value": "2"}},
                {
                    "type": "IF",
                    "condition": {
                        "op": "AND",
                        "left": {
                            "op": "==",
                            "left": {"type": "VAR", "name": "a"},
                            "right": {"type": "STRING", "value": "1"}
                        },
                        "right": {
                            "op": "==",
                            "left": {"type": "VAR", "name": "b"},
                            "right": {"type": "STRING", "value": "2"}
                        }
                    },
                    "then": [{"type": "SAY", "text": "Both match"}],
                    "elif": [],
                    "else": None
                },
                {"type": "END", "text": "Done"}
            ]
        }
        runtime = DSLRuntime(ast)
        result = runtime.start_intent("TEST")
        assert "Both match" in result

    def test_or_condition(self):
        """测试 OR 条件"""
        ast = {
            "TEST": [
                {"type": "SET", "var": "a", "value": {"type": "STRING", "value": "1"}},
                {"type": "SET", "var": "b", "value": {"type": "STRING", "value": "3"}},
                {
                    "type": "IF",
                    "condition": {
                        "op": "OR",
                        "left": {
                            "op": "==",
                            "left": {"type": "VAR", "name": "a"},
                            "right": {"type": "STRING", "value": "1"}
                        },
                        "right": {
                            "op": "==",
                            "left": {"type": "VAR", "name": "b"},
                            "right": {"type": "STRING", "value": "2"}
                        }
                    },
                    "then": [{"type": "SAY", "text": "At least one matches"}],
                    "elif": [],
                    "else": None
                },
                {"type": "END", "text": "Done"}
            ]
        }
        runtime = DSLRuntime(ast)
        result = runtime.start_intent("TEST")
        assert "At least one matches" in result


class TestControlFlow:
    """控制流测试"""

    def test_goto_label(self):
        """测试 GOTO 和标签"""
        ast = {
            "TEST": [
                {"type": "SAY", "text": "Start"},
                {"type": "GOTO", "label": "end"},
                {"type": "SAY", "text": "Skipped"},
                {"type": "LABEL", "name": "end"},
                {"type": "END", "text": "End reached"}
            ]
        }
        runtime = DSLRuntime(ast)
        result = runtime.start_intent("TEST")
        assert "Start" in result
        assert "Skipped" not in result
        assert "End reached" in result

    def test_switch_case(self):
        """测试 SWITCH-CASE"""
        ast = {
            "TEST": [
                {"type": "SET", "var": "choice", "value": {"type": "STRING", "value": "b"}},
                {
                    "type": "SWITCH",
                    "var": "choice",
                    "cases": [
                        {"value": "a", "block": [{"type": "SAY", "text": "Choice A"}]},
                        {"value": "b", "block": [{"type": "SAY", "text": "Choice B"}]}
                    ],
                    "default": [{"type": "SAY", "text": "Unknown"}]
                },
                {"type": "END", "text": "Done"}
            ]
        }
        runtime = DSLRuntime(ast)
        result = runtime.start_intent("TEST")
        assert "Choice B" in result

    def test_switch_default(self):
        """测试 SWITCH DEFAULT"""
        ast = {
            "TEST": [
                {"type": "SET", "var": "choice", "value": {"type": "STRING", "value": "x"}},
                {
                    "type": "SWITCH",
                    "var": "choice",
                    "cases": [
                        {"value": "a", "block": [{"type": "SAY", "text": "Choice A"}]}
                    ],
                    "default": [{"type": "SAY", "text": "Unknown choice"}]
                },
                {"type": "END", "text": "Done"}
            ]
        }
        runtime = DSLRuntime(ast)
        result = runtime.start_intent("TEST")
        assert "Unknown choice" in result


class TestFunctionCalls:
    """函数调用测试"""

    def test_builtin_query_order(self):
        """测试内置订单查询函数"""
        ast = {
            "TEST": [
                {"type": "CALL", "function": "query_order", "args": [{"type": "STRING", "value": "12345"}]},
                {"type": "END", "text": "Done"}
            ]
        }
        runtime = DSLRuntime(ast)
        result = runtime.start_intent("TEST")
        assert "12345" in result or "订单" in result

    def test_custom_function(self):
        """测试自定义函数"""
        ast = {
            "TEST": [
                {"type": "CALL", "function": "custom_func", "args": []},
                {"type": "END", "text": "Done"}
            ]
        }
        runtime = DSLRuntime(ast)

        # 注册自定义函数
        def my_func():
            return "Custom result"

        runtime.register_function("custom_func", my_func)
        result = runtime.start_intent("TEST")
        assert "Custom result" in result


class TestStateManagement:
    """状态管理测试"""

    def test_is_active(self):
        """测试活动状态检查"""
        ast = {
            "TEST": [
                {"type": "LISTEN", "var": "answer"},
                {"type": "END", "text": "Done"}
            ]
        }
        runtime = DSLRuntime(ast)
        assert not runtime.is_active()  # Before starting

        runtime.start_intent("TEST")  # Start intent, wait for input
        assert runtime.is_active()  # Should be active waiting for input

        runtime.execute_step("my answer")  # Provide input, END executes
        assert not runtime.is_active()  # Should be inactive after END

    def test_reset(self):
        """测试重置功能"""
        ast = {
            "TEST": [
                {"type": "SET", "var": "x", "value": {"type": "NUMBER", "value": 1}},
                {"type": "ASK", "text": "Continue?"},
                {"type": "LISTEN", "var": "y"},
                {"type": "END", "text": "Done"}
            ]
        }
        runtime = DSLRuntime(ast)
        runtime.start_intent("TEST")
        assert runtime.variables["x"] == 1
        assert runtime.is_active()

        runtime.reset()
        assert not runtime.is_active()
        assert len(runtime.variables) == 0

    def test_get_state(self):
        """测试获取状态"""
        ast = {
            "TEST": [
                {"type": "SET", "var": "x", "value": {"type": "NUMBER", "value": 42}},
                {"type": "END", "text": "Done"}
            ]
        }
        runtime = DSLRuntime(ast)
        runtime.start_intent("TEST")

        state = runtime.get_state()
        assert "variables" in state
        assert state["variables"]["x"] == 42


class TestErrorHandling:
    """错误处理测试"""

    def test_unknown_intent(self):
        """测试未知意图"""
        ast = {"TEST": [{"type": "END", "text": "Done"}]}
        runtime = DSLRuntime(ast)
        result = runtime.start_intent("UNKNOWN")
        assert "ERROR" in result

    def test_unknown_function(self):
        """测试未知函数"""
        ast = {
            "TEST": [
                {"type": "CALL", "function": "unknown_func", "args": []},
                {"type": "END", "text": "Done"}
            ]
        }
        runtime = DSLRuntime(ast)
        result = runtime.start_intent("TEST")
        assert "ERROR" in result or "not found" in result


# 向后兼容测试
def test_runtime():
    """向后兼容的测试函数"""
    ast = {
        "DEMO": [
            {"type": "SAY", "text": "Hello"},
            {"type": "END", "text": "Bye"}
        ]
    }
    r = DSLRuntime(ast)
    result = r.start_intent("DEMO")
    assert "Hello" in result
    assert "Bye" in result
