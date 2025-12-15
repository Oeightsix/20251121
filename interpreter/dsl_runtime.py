"""
DSL Runtime - 执行 DSL 脚本的运行时引擎

支持的操作:
- SAY: 输出文本
- ASK: 输出文本并等待用户输入
- LISTEN: 等待用户输入并存储到变量
- SET: 设置变量值
- IF/ELIF/ELSE: 条件分支
- GOTO: 跳转到标签
- SWITCH/CASE: 多分支选择
- CALL: 调用内置函数
- END: 结束对话
"""

from typing import Dict, List, Any, Optional, Callable
import re


class DSLRuntimeError(Exception):
    """运行时错误"""
    pass


class DSLRuntime:
    """
    DSL 运行时引擎

    负责执行解析后的 AST，管理对话状态和变量。
    """

    def __init__(self, ast: Dict[str, List[Dict]]):
        """
        初始化运行时

        Args:
            ast: 解析后的 AST，格式为 {intent_name: [actions]}
        """
        self.ast = ast
        self.current_intent: Optional[str] = None
        self.pointer: int = 0
        self.variables: Dict[str, Any] = {}
        self.labels: Dict[str, int] = {}  # label_name -> action_index
        self.waiting_for_input: bool = False
        self.pending_var: Optional[str] = None  # 等待输入时要存储的变量名
        self.pending_block: Optional[List[Dict]] = None  # IF/ELIF块内等待继续执行的剩余actions
        self._buffered_input: Optional[str] = None  # 保留一次未消费的输入，方便紧跟的 LISTEN 使用

        # 内置函数注册表
        self.functions: Dict[str, Callable] = {
            'query_order': self._builtin_query_order,
            'cancel_order': self._builtin_cancel_order,
            'get_delivery_info': self._builtin_get_delivery_info,
            'get_faq_answer': self._builtin_get_faq_answer,
            'format_time': self._builtin_format_time,
        }

    def register_function(self, name: str, func: Callable):
        """注册自定义函数"""
        self.functions[name] = func

    def start_intent(self, intent_name: str, initial_input: str = None) -> str:
        """
        启动一个意图的处理流程

        Args:
            intent_name: 意图名称
            initial_input: 用户的初始输入（可选），如果提供，会存储到 $_input 变量中

        Returns:
            机器人的响应文本
        """
        if intent_name not in self.ast:
            return f"[ERROR] Intent `{intent_name}` not defined."

        self.current_intent = intent_name
        self.pointer = 0
        self.waiting_for_input = False
        self.pending_var = None
        self.pending_block = None
        self._buffered_input = None

        # 预处理标签位置
        self._index_labels()

        # 如果提供了初始输入，存储到变量中
        if initial_input:
            self.variables['_input'] = initial_input
            self.variables['_initial_input'] = initial_input
            # 尝试根据输入预填关键变量（例如订单号）
            self._auto_seed_from_initial_input(intent_name, initial_input)
            # 避免后续 ASK 误用整句初始输入填充非预期变量（如取消原因）
            if "_initial_input" in self.variables:
                del self.variables["_initial_input"]

        return self.execute_step()

    def _index_labels(self):
        """索引当前意图中的所有标签位置"""
        self.labels.clear()
        if not self.current_intent:
            return

        actions = self.ast[self.current_intent]
        for i, action in enumerate(actions):
            if action.get("type") == "LABEL":
                self.labels[action["name"]] = i

    def execute_step(self, user_input: str = None) -> str:
        """
        执行当前步骤

        Args:
            user_input: 用户输入（如果有）

        Returns:
            机器人的响应文本
        """
        if self.current_intent is None:
            return "[SYSTEM] No active workflow."

        # 处理用户输入
        if user_input is not None:
            if self.pending_var:
                self.variables[self.pending_var] = user_input
                self.pending_var = None
                self._buffered_input = None
            else:
                self._buffered_input = user_input
            self.variables['_input'] = user_input
            self.waiting_for_input = False
        else:
            self._buffered_input = None

        output_buffer = []

        # 优先执行pending_block（IF块内ASK后的剩余代码）
        if self.pending_block:
            result = self._execute_block(self.pending_block)
            if result:
                output_buffer.append(result)
            self.pending_block = None
            # 如果还在等待输入或对话结束，直接返回
            if self.waiting_for_input or self.current_intent is None:
                return "\n".join(output_buffer) if output_buffer else ""

        # 继续执行主流程
        actions = self.ast[self.current_intent]

        while self.pointer < len(actions):
            if self.waiting_for_input:
                break

            action = actions[self.pointer]
            self.pointer += 1

            result = self._execute_action(action)

            if result:
                output_buffer.append(result)

            # 如果需要等待输入，中断循环
            if self.waiting_for_input:
                break

            # 如果对话结束，中断循环
            if self.current_intent is None:
                break

        return "\n".join(output_buffer) if output_buffer else ""

    def _execute_action(self, action: Dict) -> Optional[str]:
        """执行单个动作"""
        action_type = action.get("type")

        if action_type == "SAY":
            return self._interpolate(action["text"])

        elif action_type == "ASK":
            # 如果ASK带有变量参数（新语法：ASK $var "text"），设置pending_var
            # 这样用户输入时可以直接存储到变量，无需额外的LISTEN
            if "var" in action:
                var_name = action["var"]
                # 已有值时直接跳过等待，继续向下执行
                if var_name in self.variables:
                    self.waiting_for_input = False
                    return None
                self.pending_var = var_name
            self.waiting_for_input = True
            return self._interpolate(action["text"])

        elif action_type == "LISTEN":
            var_name = action["var"]
            if self._buffered_input is not None:
                self.variables[var_name] = self._buffered_input
                self._buffered_input = None
                self.pending_var = None
                self.waiting_for_input = False
                return None
            self.pending_var = var_name
            self.waiting_for_input = True
            return None
        elif action_type == "SET":
            var_name = action["var"]
            value = self._eval_expr(action["value"])
            self.variables[var_name] = value
            return None

        elif action_type == "IF":
            return self._execute_if(action)

        elif action_type == "SWITCH":
            return self._execute_switch(action)

        elif action_type == "GOTO":
            label = action["label"]
            if label in self.labels:
                self.pointer = self.labels[label]
            else:
                return f"[ERROR] Label `{label}` not found."
            return None

        elif action_type == "LABEL":
            # 标签本身不执行任何操作
            return None

        elif action_type == "CALL":
            return self._execute_call(action)

        elif action_type == "END":
            msg = self._interpolate(action["text"])
            self.current_intent = None
            return msg

        elif action_type == "WAIT":
            self.waiting_for_input = True
            return None

        elif action_type == "RETURN":
            self.current_intent = None
            return None

        else:
            return f"[ERROR] Unknown action type: {action_type}"

    def _execute_if(self, action: Dict) -> Optional[str]:
        """执行 IF 语句"""
        # 检查主条件
        if self._eval_condition(action["condition"]):
            return self._execute_block(action["then"])

        # 检查 ELIF 分支
        for elif_branch in action.get("elif", []):
            if self._eval_condition(elif_branch["condition"]):
                return self._execute_block(elif_branch["block"])

        # 执行 ELSE 分支
        if action.get("else"):
            return self._execute_block(action["else"])

        return None

    def _execute_switch(self, action: Dict) -> Optional[str]:
        """执行 SWITCH 语句"""
        var_name = action["var"]
        var_value = str(self.variables.get(var_name, "")).lower()

        # 检查每个 CASE
        for case in action.get("cases", []):
            case_value = case["value"].lower()
            # 支持模糊匹配：如果变量包含 case 值或相等
            if case_value in var_value or var_value == case_value:
                return self._execute_block(case["block"])

        # 执行 DEFAULT
        if action.get("default"):
            return self._execute_block(action["default"])

        return None

    def _execute_block(self, block: List[Dict]) -> Optional[str]:
        """执行代码块"""
        output_buffer = []

        for i, action in enumerate(block):
            if self.waiting_for_input or self.current_intent is None:
                break

            result = self._execute_action(action)
            if result:
                output_buffer.append(result)

            # 执行action后检查是否需要等待输入
            if self.waiting_for_input:
                # 保存剩余的actions到pending_block
                if i + 1 < len(block):
                    self.pending_block = block[i + 1:]
                break

        return "\n".join(output_buffer) if output_buffer else None

    def _execute_call(self, action: Dict) -> Optional[str]:
        """执行函数调用"""
        func_name = action["function"]
        args = [self._eval_expr(arg) for arg in action.get("args", [])]

        if func_name in self.functions:
            result = self.functions[func_name](*args)
            # 存储函数返回值
            self.variables['_result'] = result
            return result if isinstance(result, str) else None
        else:
            return f"[ERROR] Function `{func_name}` not found."

    def _eval_condition(self, condition: Dict) -> bool:
        """评估条件表达式"""
        if "op" not in condition:
            # 基本值，转为布尔
            return bool(self._eval_expr(condition))

        op = condition["op"]

        if op == "AND":
            return self._eval_condition(condition["left"]) and self._eval_condition(condition["right"])
        elif op == "OR":
            return self._eval_condition(condition["left"]) or self._eval_condition(condition["right"])
        elif op == "NOT":
            return not self._eval_condition(condition["expr"])
        elif op == "CONTAINS":
            left = str(self._eval_expr(condition["left"])).lower()
            right = str(self._eval_expr(condition["right"])).lower()
            return right in left
        elif op == "==":
            left = self._eval_expr(condition["left"])
            right = self._eval_expr(condition["right"])
            # 字符串比较忽略大小写
            if isinstance(left, str) and isinstance(right, str):
                return left.lower() == right.lower()
            return left == right
        elif op == "!=":
            left = self._eval_expr(condition["left"])
            right = self._eval_expr(condition["right"])
            if isinstance(left, str) and isinstance(right, str):
                return left.lower() != right.lower()
            return left != right
        elif op == ">":
            return self._eval_expr(condition["left"]) > self._eval_expr(condition["right"])
        elif op == "<":
            return self._eval_expr(condition["left"]) < self._eval_expr(condition["right"])
        elif op == ">=":
            return self._eval_expr(condition["left"]) >= self._eval_expr(condition["right"])
        elif op == "<=":
            return self._eval_expr(condition["left"]) <= self._eval_expr(condition["right"])
        else:
            raise DSLRuntimeError(f"Unknown operator: {op}")

    def _eval_expr(self, expr: Dict) -> Any:
        """评估表达式"""
        if not isinstance(expr, dict):
            return expr

        expr_type = expr.get("type")

        if expr_type == "VAR":
            return self.variables.get(expr["name"], "")
        elif expr_type == "STRING":
            return expr["value"]
        elif expr_type == "NUMBER":
            return expr["value"]
        elif expr_type == "BOOL":
            return expr["value"]
        elif expr_type == "IDENT":
            # 标识符可能是变量名或布尔值
            name = expr["name"]
            if name.lower() == "true":
                return True
            elif name.lower() == "false":
                return False
            return self.variables.get(name, "")
        else:
            return expr

    def _interpolate(self, text: str) -> str:
        """变量插值：将 $var 替换为变量值"""
        def replace_var(match):
            var_name = match.group(1)
            return str(self.variables.get(var_name, f"${var_name}"))

        return re.sub(r'\$(\w+)', replace_var, text)

    def _auto_seed_from_initial_input(self, intent_name: str, initial_input: str):
        """
        根据初始输入预填关键变量，减少重复提问。
        当前用于：订单查询/取消自动提取订单号；FAQ 直接将问题填入 topic。
        """
        order_id = self._extract_order_id(initial_input)
        if order_id and intent_name in ("ORDER_QUERY", "ORDER_CANCEL"):
            # 仅在尚未显式设置时预填
            if "order_id" not in self.variables:
                self.variables["order_id"] = order_id
            # 记录检测结果，便于后续调试或模板插值
            self.variables["_detected_order_id"] = order_id
        if intent_name == "FAQ" and initial_input:
            # 将用户问句直接作为 topic，让 FAQ 脚本无需再次询问
            if "topic" not in self.variables:
                self.variables["topic"] = initial_input

    @staticmethod
    def _extract_order_id(text: str) -> Optional[str]:
        """
        简单订单号提取：捕获长度>=4的数字或字母数字串。
        优先返回包含数字的命中，避免把纯中文截断。
        """
        candidates = re.findall(r"[A-Za-z0-9]{4,32}", text)
        if not candidates:
            return None
        # 优先选择含数字且长度大的，避免误取纯字母短串
        candidates_sorted = sorted(
            candidates,
            key=lambda c: (any(ch.isdigit() for ch in c), len(c)),
            reverse=True,
        )
        return candidates_sorted[0]

    # ==================== 内置函数实现 ====================

    def _builtin_query_order(self, order_id: str = None) -> str:
        """查询订单状态（模拟）"""
        if not order_id:
            order_id = self.variables.get('order_id', 'unknown')

        # 模拟订单数据
        mock_orders = {
            '12345': {'status': '运输中', 'location': '北京分拣中心', 'eta': '预计明天送达'},
            '12346': {'status': '已签收', 'location': '已送达', 'eta': ''},
            '12347': {'status': '待发货', 'location': '商家仓库', 'eta': '预计后天发货'},
        }

        if order_id in mock_orders:
            order = mock_orders[order_id]
            return f"订单 {order_id}：{order['status']}，位置：{order['location']}。{order['eta']}"
        else:
            return f"订单 {order_id}：查询中，请稍候... 当前状态：处理中"

    def _builtin_cancel_order(self, order_id: str = None) -> str:
        """取消订单（模拟）"""
        if not order_id:
            order_id = self.variables.get('order_id', 'unknown')
        return f"订单 {order_id} 取消申请已提交，预计 1-2 个工作日内处理完成。"

    def _builtin_get_delivery_info(self, topic: str = None) -> str:
        """获取快递信息"""
        if not topic:
            topic = self.variables.get('topic', '')

        info = {
            '时效': '普通快递 3-5 天，加急快递 1-2 天，同城当日达。',
            '费用': '首重 10 元/kg，续重 5 元/kg。偏远地区另计。',
            '范围': '支持全国 31 个省市自治区，港澳台及海外暂不支持。',
        }

        for key, value in info.items():
            if key in str(topic):
                return value
        return "请问您想了解快递时效、费用还是配送范围？"

    def _builtin_get_faq_answer(self, question: str = None) -> str:
        """获取 FAQ 答案"""
        if not question:
            question = self.variables.get('_input', '')

        faq_db = {
            ('退款', '退货', '售后'): '退款流程：订单详情页点击"申请退款"，填写原因后提交。7天内无理由退换，15天内质量问题可退。',
            ('发票', '开票'): '发票申请：订单完成后，在订单详情页点击"申请发票"，支持电子发票和纸质发票。',
            ('支付', '付款', '付不了'): '支持支付宝、微信、银行卡等多种支付方式。如遇支付问题，请检查网络或更换支付方式。',
            ('会员', 'VIP', '积分'): '会员权益：普通会员消费积分，VIP会员享 95 折优惠和专属客服。',
            ('优惠', '折扣', '促销'): '当前促销活动：满 200 减 30，新用户首单立减 10 元。',
        }

        question_lower = question.lower()
        for keywords, answer in faq_db.items():
            for keyword in keywords:
                if keyword in question_lower:
                    return answer

        return None

    def _builtin_format_time(self, timestamp: str = None) -> str:
        """格式化时间"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # ==================== 状态查询方法 ====================

    def get_state(self) -> Dict:
        """获取当前运行时状态"""
        return {
            'current_intent': self.current_intent,
            'pointer': self.pointer,
            'variables': self.variables.copy(),
            'waiting_for_input': self.waiting_for_input,
        }

    def is_active(self) -> bool:
        """检查是否有活动的对话流程"""
        return self.current_intent is not None

    def reset(self):
        """重置运行时状态"""
        self.current_intent = None
        self.pointer = 0
        self.variables.clear()
        self.labels.clear()
        self.waiting_for_input = False
        self.pending_var = None
        self.pending_block = None
        self._buffered_input = None
