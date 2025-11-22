"""
DSL Parser 测试

测试解析器对各种 DSL 语法的解析能力。
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from interpreter.dsl_parser import DSLParser, DSLParseError


class TestBasicParsing:
    """基本语法解析测试"""

    def setup_method(self):
        self.parser = DSLParser()

    def test_simple_intent(self):
        """测试简单意图解析"""
        dsl = '''
        INTENT "TEST" {
            SAY "Hello"
            END "Goodbye"
        }
        '''
        ast = self.parser.parse(dsl)
        assert "TEST" in ast
        assert len(ast["TEST"]) == 2
        assert ast["TEST"][0]["type"] == "SAY"
        assert ast["TEST"][0]["text"] == "Hello"
        assert ast["TEST"][1]["type"] == "END"

    def test_multiple_intents(self):
        """测试多个意图解析"""
        dsl = '''
        INTENT "A" {
            SAY "Intent A"
            END "Done"
        }
        INTENT "B" {
            SAY "Intent B"
            END "Done"
        }
        '''
        ast = self.parser.parse(dsl)
        assert "A" in ast
        assert "B" in ast

    def test_ask_action(self):
        """测试 ASK 动作"""
        dsl = '''
        INTENT "TEST" {
            ASK "What is your name?"
            END "Done"
        }
        '''
        ast = self.parser.parse(dsl)
        assert ast["TEST"][0]["type"] == "ASK"
        assert ast["TEST"][0]["text"] == "What is your name?"

    def test_listen_action(self):
        """测试 LISTEN 动作"""
        dsl = '''
        INTENT "TEST" {
            LISTEN $name
            END "Done"
        }
        '''
        ast = self.parser.parse(dsl)
        assert ast["TEST"][0]["type"] == "LISTEN"
        assert ast["TEST"][0]["var"] == "name"


class TestVariables:
    """变量相关测试"""

    def setup_method(self):
        self.parser = DSLParser()

    def test_set_string_variable(self):
        """测试设置字符串变量"""
        dsl = '''
        INTENT "TEST" {
            SET $name = "John"
            END "Done"
        }
        '''
        ast = self.parser.parse(dsl)
        assert ast["TEST"][0]["type"] == "SET"
        assert ast["TEST"][0]["var"] == "name"
        assert ast["TEST"][0]["value"]["type"] == "STRING"
        assert ast["TEST"][0]["value"]["value"] == "John"

    def test_set_number_variable(self):
        """测试设置数字变量"""
        dsl = '''
        INTENT "TEST" {
            SET $count = 42
            END "Done"
        }
        '''
        ast = self.parser.parse(dsl)
        assert ast["TEST"][0]["value"]["type"] == "NUMBER"
        assert ast["TEST"][0]["value"]["value"] == 42


class TestConditionals:
    """条件语句测试"""

    def setup_method(self):
        self.parser = DSLParser()

    def test_simple_if(self):
        """测试简单 IF 语句"""
        dsl = '''
        INTENT "TEST" {
            IF $flag == "yes" {
                SAY "Yes!"
            }
            END "Done"
        }
        '''
        ast = self.parser.parse(dsl)
        if_stmt = ast["TEST"][0]
        assert if_stmt["type"] == "IF"
        assert if_stmt["condition"]["op"] == "=="
        assert len(if_stmt["then"]) == 1

    def test_if_else(self):
        """测试 IF-ELSE 语句"""
        dsl = '''
        INTENT "TEST" {
            IF $x == "a" {
                SAY "A"
            } ELSE {
                SAY "Not A"
            }
            END "Done"
        }
        '''
        ast = self.parser.parse(dsl)
        if_stmt = ast["TEST"][0]
        assert if_stmt["else"] is not None
        assert len(if_stmt["else"]) == 1

    def test_if_elif_else(self):
        """测试 IF-ELIF-ELSE 语句"""
        dsl = '''
        INTENT "TEST" {
            IF $x == "a" {
                SAY "A"
            } ELIF $x == "b" {
                SAY "B"
            } ELSE {
                SAY "Other"
            }
            END "Done"
        }
        '''
        ast = self.parser.parse(dsl)
        if_stmt = ast["TEST"][0]
        assert len(if_stmt["elif"]) == 1
        assert if_stmt["else"] is not None

    def test_contains_condition(self):
        """测试 CONTAINS 条件"""
        dsl = '''
        INTENT "TEST" {
            IF $input CONTAINS "hello" {
                SAY "Greeting detected"
            }
            END "Done"
        }
        '''
        ast = self.parser.parse(dsl)
        condition = ast["TEST"][0]["condition"]
        assert condition["op"] == "CONTAINS"

    def test_and_or_conditions(self):
        """测试 AND/OR 条件"""
        dsl = '''
        INTENT "TEST" {
            IF $a == "1" AND $b == "2" {
                SAY "Both"
            }
            IF $a == "1" OR $b == "2" {
                SAY "Either"
            }
            END "Done"
        }
        '''
        ast = self.parser.parse(dsl)
        assert ast["TEST"][0]["condition"]["op"] == "AND"
        assert ast["TEST"][1]["condition"]["op"] == "OR"


class TestControlFlow:
    """控制流测试"""

    def setup_method(self):
        self.parser = DSLParser()

    def test_label_and_goto(self):
        """测试标签和跳转"""
        dsl = '''
        INTENT "TEST" {
            @start
            SAY "Start"
            GOTO start
            END "Done"
        }
        '''
        ast = self.parser.parse(dsl)
        assert ast["TEST"][0]["type"] == "LABEL"
        assert ast["TEST"][0]["name"] == "start"
        assert ast["TEST"][2]["type"] == "GOTO"
        assert ast["TEST"][2]["label"] == "start"

    def test_switch_case(self):
        """测试 SWITCH-CASE 语句"""
        dsl = '''
        INTENT "TEST" {
            SWITCH $choice {
                CASE "a" {
                    SAY "Choice A"
                }
                CASE "b" {
                    SAY "Choice B"
                }
                DEFAULT {
                    SAY "Unknown"
                }
            }
            END "Done"
        }
        '''
        ast = self.parser.parse(dsl)
        switch = ast["TEST"][0]
        assert switch["type"] == "SWITCH"
        assert switch["var"] == "choice"
        assert len(switch["cases"]) == 2
        assert switch["default"] is not None


class TestFunctionCalls:
    """函数调用测试"""

    def setup_method(self):
        self.parser = DSLParser()

    def test_call_no_args(self):
        """测试无参数函数调用"""
        dsl = '''
        INTENT "TEST" {
            CALL get_time()
            END "Done"
        }
        '''
        ast = self.parser.parse(dsl)
        call = ast["TEST"][0]
        assert call["type"] == "CALL"
        assert call["function"] == "get_time"
        assert len(call["args"]) == 0

    def test_call_with_args(self):
        """测试带参数函数调用"""
        dsl = '''
        INTENT "TEST" {
            CALL query_order("12345")
            END "Done"
        }
        '''
        ast = self.parser.parse(dsl)
        call = ast["TEST"][0]
        assert call["function"] == "query_order"
        assert len(call["args"]) == 1


class TestComments:
    """注释测试"""

    def setup_method(self):
        self.parser = DSLParser()

    def test_single_line_comments(self):
        """测试单行注释"""
        dsl = '''
        # This is a comment
        INTENT "TEST" {
            SAY "Hello"
            END "Done"
        }
        '''
        ast = self.parser.parse(dsl)
        assert "TEST" in ast
        assert len(ast["TEST"]) == 2


class TestRealWorldScripts:
    """真实脚本测试"""

    def setup_method(self):
        self.parser = DSLParser()

    def test_parse_faq_script(self):
        """测试解析 FAQ 脚本"""
        script_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "scripts", "faq.dsl"
        )
        if os.path.exists(script_path):
            ast = self.parser.parse_file(script_path)
            assert "FAQ" in ast

    def test_parse_order_script(self):
        """测试解析订单脚本"""
        script_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "scripts", "order.dsl"
        )
        if os.path.exists(script_path):
            ast = self.parser.parse_file(script_path)
            assert "ORDER_QUERY" in ast


# 向后兼容测试
def test_parser():
    """向后兼容的测试函数"""
    parser = DSLParser()
    dsl = '''
    INTENT "TEST" {
        SAY "Hello"
        END "Bye"
    }
    '''
    ast = parser.parse(dsl)
    assert "TEST" in ast
    assert len(ast["TEST"]) == 2
