"""
DSL Parser - 将 DSL 脚本解析为抽象语法树 (AST)

支持的语法:
- INTENT "name" { ... }     定义意图处理流程
- SAY "text"                机器人说话
- ASK "text"                机器人提问
- ASK $var "text"           机器人提问并存储用户输入到变量（新增）
- LISTEN $var               监听用户输入并存储到变量
- SET $var = value          设置变量
- IF condition { } ELIF { } ELSE { }  条件分支
- GOTO label                跳转到标签
- @label                    定义标签
- END "text"                结束对话
- CALL function(args)       调用内置函数

条件表达式:
- $var CONTAINS "keyword"   字符串包含
- $var == "value"           相等比较
- $var != "value"           不等比较
- condition AND condition   逻辑与
- condition OR condition    逻辑或
- NOT condition             逻辑非
"""

import re
from typing import Dict, List, Any, Optional


class DSLParseError(Exception):
    """DSL 解析错误"""
    def __init__(self, message: str, line: int = None):
        self.line = line
        super().__init__(f"Line {line}: {message}" if line else message)


class Token:
    """词法单元"""
    def __init__(self, type_: str, value: Any, line: int):
        self.type = type_
        self.value = value
        self.line = line

    def __repr__(self):
        return f"Token({self.type}, {self.value!r}, line={self.line})"


class Lexer:
    """词法分析器"""

    KEYWORDS = {
        'INTENT', 'SAY', 'ASK', 'LISTEN', 'SET', 'IF', 'ELIF', 'ELSE',
        'GOTO', 'END', 'CALL', 'AND', 'OR', 'NOT', 'CONTAINS', 'SWITCH',
        'CASE', 'DEFAULT', 'SPEAK', 'WAIT', 'TIMEOUT', 'RETRY', 'RETURN'
    }

    TOKEN_PATTERNS = [
        (r'#[^\n]*', None),  # 注释，跳过
        (r'\s+', None),  # 空白，跳过
        (r'"[^"]*"', 'STRING'),  # 双引号字符串（支持中文）
        (r"'[^']*'", 'STRING'),  # 单引号字符串
        (r'\d+\.?\d*', 'NUMBER'),  # 数字
        (r'\$[a-zA-Z_][a-zA-Z0-9_]*', 'VAR'),  # 变量 $name
        (r'@[a-zA-Z_][a-zA-Z0-9_]*', 'LABEL'),  # 标签 @name
        (r'[a-zA-Z_][a-zA-Z0-9_]*', 'IDENT'),  # 标识符
        (r'==', 'EQ'),
        (r'!=', 'NE'),
        (r'>=', 'GE'),
        (r'<=', 'LE'),
        (r'>', 'GT'),
        (r'<', 'LT'),
        (r'\{', 'LBRACE'),
        (r'\}', 'RBRACE'),
        (r'\(', 'LPAREN'),
        (r'\)', 'RPAREN'),
        (r',', 'COMMA'),
        (r'=', 'ASSIGN'),
    ]

    def __init__(self, text: str):
        self.text = text
        self.pos = 0
        self.line = 1
        self.tokens = []

    def tokenize(self) -> List[Token]:
        """将源代码转换为 token 列表"""
        while self.pos < len(self.text):
            match = None
            for pattern, token_type in self.TOKEN_PATTERNS:
                regex = re.compile(pattern)
                match = regex.match(self.text, self.pos)
                if match:
                    value = match.group(0)
                    # 更新行号
                    self.line += value.count('\n')

                    if token_type:  # 不是空白或注释
                        # 处理字符串，去掉引号并处理转义
                        if token_type == 'STRING':
                            value = value[1:-1]  # 去掉引号
                            value = value.replace('\\"', '"').replace("\\'", "'")
                            value = value.replace('\\n', '\n').replace('\\t', '\t')
                        # 处理数字
                        elif token_type == 'NUMBER':
                            value = float(value) if '.' in value else int(value)
                        # 处理关键字
                        elif token_type == 'IDENT' and value.upper() in self.KEYWORDS:
                            token_type = value.upper()
                            value = value.upper()

                        self.tokens.append(Token(token_type, value, self.line))

                    self.pos = match.end()
                    break

            if not match:
                raise DSLParseError(
                    f"Unexpected character: {self.text[self.pos]!r}",
                    self.line
                )

        self.tokens.append(Token('EOF', None, self.line))
        return self.tokens


class Parser:
    """语法分析器 - 将 token 序列解析为 AST"""

    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0

    def current(self) -> Token:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else self.tokens[-1]

    def peek(self, offset: int = 0) -> Token:
        pos = self.pos + offset
        return self.tokens[pos] if pos < len(self.tokens) else self.tokens[-1]

    def advance(self) -> Token:
        token = self.current()
        self.pos += 1
        return token

    def expect(self, type_: str) -> Token:
        token = self.current()
        if token.type != type_:
            raise DSLParseError(
                f"Expected {type_}, got {token.type} ({token.value!r})",
                token.line
            )
        return self.advance()

    def match(self, *types) -> bool:
        return self.current().type in types

    def parse(self) -> Dict[str, List[Dict]]:
        """解析整个 DSL 程序，返回 AST"""
        ast = {}

        while not self.match('EOF'):
            if self.match('INTENT'):
                intent_name, actions = self.parse_intent()
                ast[intent_name] = actions
            else:
                raise DSLParseError(
                    f"Expected INTENT, got {self.current().type}",
                    self.current().line
                )

        return ast

    def parse_intent(self) -> tuple:
        """解析 INTENT 块"""
        self.expect('INTENT')
        name_token = self.expect('STRING')
        intent_name = name_token.value

        self.expect('LBRACE')
        actions = self.parse_block()
        self.expect('RBRACE')

        return intent_name, actions

    def parse_block(self) -> List[Dict]:
        """解析代码块（一系列语句）"""
        actions = []

        while not self.match('RBRACE', 'EOF', 'ELIF', 'ELSE'):
            action = self.parse_statement()
            if action:
                actions.append(action)

        return actions

    def parse_statement(self) -> Optional[Dict]:
        """解析单条语句"""
        token = self.current()

        if token.type == 'SAY':
            return self.parse_say()
        elif token.type == 'ASK':
            return self.parse_ask()
        elif token.type == 'LISTEN':
            return self.parse_listen()
        elif token.type == 'SET':
            return self.parse_set()
        elif token.type == 'IF':
            return self.parse_if()
        elif token.type == 'GOTO':
            return self.parse_goto()
        elif token.type == 'LABEL':
            return self.parse_label()
        elif token.type == 'END':
            return self.parse_end()
        elif token.type == 'CALL':
            return self.parse_call()
        elif token.type == 'SWITCH':
            return self.parse_switch()
        elif token.type == 'SPEAK':
            return self.parse_speak()
        elif token.type == 'WAIT':
            return self.parse_wait()
        elif token.type == 'RETURN':
            return self.parse_return()
        else:
            raise DSLParseError(
                f"Unexpected token: {token.type} ({token.value!r})",
                token.line
            )

    def parse_say(self) -> Dict:
        """解析 SAY "text" """
        self.expect('SAY')
        text = self.expect('STRING').value
        return {"type": "SAY", "text": text}

    def parse_ask(self) -> Dict:
        """解析 ASK "text" 或 ASK $var "text" """
        self.expect('ASK')

        # 检查是否有变量参数（新语法：ASK $var "text"）
        var_name = None
        if self.match('VAR'):
            var_token = self.advance()
            var_name = var_token.value[1:]  # 去掉 $

        text = self.expect('STRING').value

        # 如果有变量参数，返回包含var字段的AST
        if var_name:
            return {"type": "ASK", "text": text, "var": var_name}
        else:
            return {"type": "ASK", "text": text}

    def parse_listen(self) -> Dict:
        """解析 LISTEN $var """
        self.expect('LISTEN')
        var_token = self.expect('VAR')
        var_name = var_token.value[1:]  # 去掉 $
        return {"type": "LISTEN", "var": var_name}

    def parse_set(self) -> Dict:
        """解析 SET $var = expr """
        self.expect('SET')
        var_token = self.expect('VAR')
        var_name = var_token.value[1:]  # 去掉 $
        self.expect('ASSIGN')
        expr = self.parse_expression()
        return {"type": "SET", "var": var_name, "value": expr}

    def parse_if(self) -> Dict:
        """解析 IF condition { block } [ELIF condition { block }]* [ELSE { block }] """
        self.expect('IF')
        condition = self.parse_condition()
        self.expect('LBRACE')
        then_block = self.parse_block()
        self.expect('RBRACE')

        elif_branches = []
        else_block = None

        while self.match('ELIF'):
            self.advance()
            elif_cond = self.parse_condition()
            self.expect('LBRACE')
            elif_block = self.parse_block()
            self.expect('RBRACE')
            elif_branches.append({"condition": elif_cond, "block": elif_block})

        if self.match('ELSE'):
            self.advance()
            self.expect('LBRACE')
            else_block = self.parse_block()
            self.expect('RBRACE')

        return {
            "type": "IF",
            "condition": condition,
            "then": then_block,
            "elif": elif_branches,
            "else": else_block
        }

    def parse_condition(self) -> Dict:
        """解析条件表达式"""
        return self.parse_or_expr()

    def parse_or_expr(self) -> Dict:
        """解析 OR 表达式"""
        left = self.parse_and_expr()

        while self.match('OR'):
            self.advance()
            right = self.parse_and_expr()
            left = {"op": "OR", "left": left, "right": right}

        return left

    def parse_and_expr(self) -> Dict:
        """解析 AND 表达式"""
        left = self.parse_not_expr()

        while self.match('AND'):
            self.advance()
            right = self.parse_not_expr()
            left = {"op": "AND", "left": left, "right": right}

        return left

    def parse_not_expr(self) -> Dict:
        """解析 NOT 表达式"""
        if self.match('NOT'):
            self.advance()
            expr = self.parse_not_expr()
            return {"op": "NOT", "expr": expr}
        return self.parse_comparison()

    def parse_comparison(self) -> Dict:
        """解析比较表达式"""
        left = self.parse_primary()

        if self.match('CONTAINS'):
            self.advance()
            right = self.parse_primary()
            return {"op": "CONTAINS", "left": left, "right": right}
        elif self.match('EQ'):
            self.advance()
            right = self.parse_primary()
            return {"op": "==", "left": left, "right": right}
        elif self.match('NE'):
            self.advance()
            right = self.parse_primary()
            return {"op": "!=", "left": left, "right": right}
        elif self.match('GT'):
            self.advance()
            right = self.parse_primary()
            return {"op": ">", "left": left, "right": right}
        elif self.match('LT'):
            self.advance()
            right = self.parse_primary()
            return {"op": "<", "left": left, "right": right}
        elif self.match('GE'):
            self.advance()
            right = self.parse_primary()
            return {"op": ">=", "left": left, "right": right}
        elif self.match('LE'):
            self.advance()
            right = self.parse_primary()
            return {"op": "<=", "left": left, "right": right}

        return left

    def parse_primary(self) -> Dict:
        """解析基本表达式（变量、字符串、数字）"""
        token = self.current()

        if token.type == 'VAR':
            self.advance()
            return {"type": "VAR", "name": token.value[1:]}
        elif token.type == 'STRING':
            self.advance()
            return {"type": "STRING", "value": token.value}
        elif token.type == 'NUMBER':
            self.advance()
            return {"type": "NUMBER", "value": token.value}
        elif token.type == 'IDENT':
            # 处理 true/false
            if token.value.lower() in ('true', 'false'):
                self.advance()
                return {"type": "BOOL", "value": token.value.lower() == 'true'}
            self.advance()
            return {"type": "IDENT", "name": token.value}
        elif token.type == 'LPAREN':
            self.advance()
            expr = self.parse_condition()
            self.expect('RPAREN')
            return expr
        else:
            raise DSLParseError(
                f"Unexpected token in expression: {token.type}",
                token.line
            )

    def parse_expression(self) -> Dict:
        """解析普通表达式（用于赋值等）"""
        return self.parse_primary()

    def parse_goto(self) -> Dict:
        """解析 GOTO label """
        self.expect('GOTO')
        if self.match('LABEL'):
            label = self.advance().value[1:]  # 去掉 @
        elif self.match('IDENT'):
            label = self.advance().value
        else:
            raise DSLParseError("Expected label after GOTO", self.current().line)
        return {"type": "GOTO", "label": label}

    def parse_label(self) -> Dict:
        """解析 @label """
        token = self.expect('LABEL')
        label_name = token.value[1:]  # 去掉 @
        return {"type": "LABEL", "name": label_name}

    def parse_end(self) -> Dict:
        """解析 END "text" """
        self.expect('END')
        text = self.expect('STRING').value
        return {"type": "END", "text": text}

    def parse_call(self) -> Dict:
        """解析 CALL function(args) """
        self.expect('CALL')
        func_name = self.expect('IDENT').value
        self.expect('LPAREN')

        args = []
        if not self.match('RPAREN'):
            args.append(self.parse_expression())
            while self.match('COMMA'):
                self.advance()
                args.append(self.parse_expression())

        self.expect('RPAREN')
        return {"type": "CALL", "function": func_name, "args": args}

    def parse_switch(self) -> Dict:
        """解析 SWITCH $var { CASE "value" { } ... DEFAULT { } } """
        self.expect('SWITCH')
        var_token = self.expect('VAR')
        var_name = var_token.value[1:]
        self.expect('LBRACE')

        cases = []
        default = None

        while not self.match('RBRACE'):
            if self.match('CASE'):
                self.advance()
                value = self.expect('STRING').value
                self.expect('LBRACE')
                block = self.parse_block()
                self.expect('RBRACE')
                cases.append({"value": value, "block": block})
            elif self.match('DEFAULT'):
                self.advance()
                self.expect('LBRACE')
                default = self.parse_block()
                self.expect('RBRACE')
            else:
                raise DSLParseError(
                    f"Expected CASE or DEFAULT in SWITCH",
                    self.current().line
                )

        self.expect('RBRACE')
        return {"type": "SWITCH", "var": var_name, "cases": cases, "default": default}

    def parse_speak(self) -> Dict:
        """解析 SPEAK "text" - SAY 的别名，用于格式化输出"""
        self.expect('SPEAK')
        text = self.expect('STRING').value
        return {"type": "SAY", "text": text}

    def parse_wait(self) -> Dict:
        """解析 WAIT - 等待用户输入但不存储"""
        self.expect('WAIT')
        return {"type": "WAIT"}

    def parse_return(self) -> Dict:
        """解析 RETURN - 从当前意图返回"""
        self.expect('RETURN')
        return {"type": "RETURN"}


class DSLParser:
    """DSL 解析器主类"""

    def parse(self, text: str) -> Dict[str, List[Dict]]:
        """
        解析 DSL 文本，返回 AST

        Args:
            text: DSL 源代码

        Returns:
            AST 字典，格式为 {intent_name: [actions]}
        """
        lexer = Lexer(text)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        return parser.parse()

    def parse_file(self, filepath: str) -> Dict[str, List[Dict]]:
        """解析 DSL 文件"""
        with open(filepath, 'r', encoding='utf-8') as f:
            return self.parse(f.read())


# 保持向后兼容
__all__ = ['DSLParser', 'DSLParseError']
