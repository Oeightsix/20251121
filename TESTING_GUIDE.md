# 自动化测试架构说明

本项目包含完整的自动化测试体系，所有 **97 个测试** 已通过验证。

---

## 测试文件架构

```
tests/
├── conftest.py              # pytest 配置和共享 fixtures
├── test_parser.py           # DSL 解析器单元测试
├── test_runtime.py          # DSL 运行时单元测试
├── test_intent.py           # 意图识别单元测试
├── test_integration.py      # 集成测试（解析 + 运行时 + 意图识别）
├── test_all_fixes.py        # 回归测试（修复验证）
└── test_intent_interrupt.py # 意图中断测试
```

---

## 1. `conftest.py` - 测试配置和共享 Fixtures

**作用**：提供所有测试文件共享的 pytest fixtures（测试夹具）

**主要内容**：
```python
@pytest.fixture(scope="module")
def dsl_ast():
    """加载所有 DSL 脚本，整个测试模块共享（提高性能）"""
    # 一次性加载所有 *.dsl 文件并解析为 AST
    return merged_ast

@pytest.fixture
def runtime(dsl_ast):
    """为每个测试提供全新的 runtime 实例（隔离状态）"""
    return DSLRuntime(dsl_ast)

@pytest.fixture
def recognizer():
    """提供意图识别器实例"""
    return LLMIntentRecognizer(api_key="test-key")
```

**设计理念**：
- **scope="module"**：dsl_ast 在整个测试模块中只加载一次，避免重复解析
- **每个测试独立**：runtime 是函数级别的 fixture，确保测试之间状态隔离
- **DRY 原则**：避免在每个测试中重复初始化代码

---

## 2. `test_parser.py` - DSL 解析器单元测试（19 个测试）

**作用**：测试 DSL 语法解析器 (`dsl_parser.py`) 的正确性

**测试类别**：

### 2.1 基本解析 (TestBasicParsing)
```python
def test_simple_intent():
    """测试单个意图的解析"""
    dsl = 'INTENT "TEST" { SAY "Hello" END "Done" }'
    ast = parser.parse(dsl)
    assert "TEST" in ast

def test_ask_action():
    """测试 ASK 指令解析"""
    # 验证 ASK $var "text" 新语法

def test_listen_action():
    """测试 LISTEN 指令解析"""
    # 验证 LISTEN $var 解析为正确的 AST
```

### 2.2 变量处理 (TestVariables)
```python
def test_set_string_variable():
    """测试字符串变量赋值"""
    # SET $name = "Alice"

def test_set_number_variable():
    """测试数字变量赋值"""
    # SET $count = 42
```

### 2.3 条件语句 (TestConditionals)
```python
def test_simple_if():
    """测试 IF 条件"""
    # IF $x == "1" { SAY "Match" }

def test_if_elif_else():
    """测试 IF/ELIF/ELSE 多分支"""

def test_contains_condition():
    """测试 CONTAINS 运算符"""
    # IF $text CONTAINS "keyword"

def test_and_or_conditions():
    """测试 AND/OR 逻辑运算"""
    # IF $a == "1" AND $b == "2"
```

### 2.4 控制流 (TestControlFlow)
```python
def test_label_and_goto():
    """测试标签和跳转"""
    # @loop
    # GOTO loop

def test_switch_case():
    """测试 SWITCH/CASE 语句"""
    # SWITCH $choice { CASE "1" { ... } DEFAULT { ... } }
```

### 2.5 函数调用 (TestFunctionCalls)
```python
def test_call_no_args():
    """测试无参数函数调用"""
    # CALL get_time()

def test_call_with_args():
    """测试带参数函数调用"""
    # CALL query_order($order_id)
```

### 2.6 注释和真实脚本 (TestComments, TestRealWorldScripts)
```python
def test_single_line_comments():
    """测试 # 注释解析"""

def test_parse_faq_script():
    """测试解析真实的 faq.dsl 脚本"""

def test_parse_order_script():
    """测试解析真实的 order.dsl 脚本"""
```

**设计理念**：
- **全面覆盖**：覆盖所有 DSL 语法特性
- **边界测试**：测试嵌套、空值、特殊字符等边界情况
- **真实场景**：使用实际的 DSL 脚本验证

---

## 3. `test_runtime.py` - DSL 运行时单元测试（23 个测试）

**作用**：测试 DSL 运行时引擎 (`dsl_runtime.py`) 的执行逻辑

**测试类别**：

### 3.1 基本动作 (TestBasicActions)
```python
def test_say_action():
    """测试 SAY 指令执行"""
    # 验证输出内容正确

def test_ask_action():
    """测试 ASK 指令执行"""
    # 验证等待用户输入

def test_listen_action():
    """测试 LISTEN 指令执行"""
    # 验证变量正确存储用户输入

def test_end_action():
    """测试 END 指令执行"""
    # 验证对话结束，runtime.is_active() == False
```

### 3.2 变量管理 (TestVariables)
```python
def test_set_variable():
    """测试变量赋值"""
    # SET $name = "Alice"
    # 验证 runtime.variables["name"] == "Alice"

def test_variable_interpolation():
    """测试变量插值"""
    # SAY "Hello, $name!"
    # 验证输出 "Hello, Alice!"

def test_user_input_stored():
    """测试用户输入存储"""
    # 验证 $_input 变量自动存储
```

### 3.3 条件执行 (TestConditionals)
```python
def test_if_true():
    """测试 IF 条件为真的执行路径"""

def test_if_false_else():
    """测试 IF 条件为假，执行 ELSE 分支"""

def test_contains_condition():
    """测试 CONTAINS 条件判断（忽略大小写）"""

def test_and_condition():
    """测试 AND 逻辑"""

def test_or_condition():
    """测试 OR 逻辑"""
```

### 3.4 控制流执行 (TestControlFlow)
```python
def test_goto_label():
    """测试 GOTO 跳转到标签"""

def test_switch_case():
    """测试 SWITCH 多分支选择"""

def test_switch_default():
    """测试 SWITCH 默认分支"""
```

### 3.5 函数调用 (TestFunctionCalls)
```python
def test_builtin_query_order():
    """测试内置函数 query_order()"""
    # 验证返回模拟订单信息

def test_custom_function():
    """测试自定义函数注册和调用"""
    # runtime.register_function("custom", func)
    # CALL custom()
```

### 3.6 状态管理 (TestStateManagement)
```python
def test_is_active():
    """测试对话状态查询"""
    # 验证 runtime.is_active() 正确反映对话状态

def test_reset():
    """测试状态重置"""
    # runtime.reset() 清空所有变量和状态

def test_get_state():
    """测试获取完整状态"""
    # 验证返回当前意图、指针、变量等
```

### 3.7 错误处理 (TestErrorHandling)
```python
def test_unknown_intent():
    """测试启动未定义的意图"""
    # 验证返回错误信息

def test_unknown_function():
    """测试调用未注册的函数"""
    # 验证返回错误信息
```

**设计理念**：
- **黑盒测试**：验证输入输出，不关心内部实现
- **状态验证**：检查变量、指针、waiting_for_input 等状态
- **覆盖异常**：测试错误输入的处理

---

## 4. `test_intent.py` - 意图识别单元测试（17 个测试）

**作用**：测试意图识别器 (`llm_intent.py`) 的规则匹配和回退逻辑

**测试类别**：

### 4.1 意图映射 (TestIntentMapping)
```python
def test_intent_map_exists():
    """测试 INTENT_MAP 字典存在"""

def test_intent_map_values():
    """测试 INTENT_MAP 映射到正确的 DSL 意图名"""
    # "greeting" -> "GREETING"
    # "order" -> "ORDER_QUERY"
```

### 4.2 规则识别 (TestRuleBasedRecognition)
```python
def test_greeting_recognition():
    """测试问候语识别"""
    # "你好" -> "GREETING"
    # "hello" -> "GREETING"

def test_order_query_recognition():
    """测试订单查询识别"""
    # "查订单" -> "ORDER_QUERY"
    # "物流" -> "ORDER_QUERY"

def test_cancel_recognition():
    """测试取消订单识别"""
    # "取消订单" -> "ORDER_CANCEL"
    # "退款" -> "ORDER_CANCEL"

def test_faq_recognition():
    """测试 FAQ 识别"""
    # "快递多久" -> "FAQ"
    # "时效" -> "FAQ"

def test_unknown_text():
    """测试未匹配文本"""
    # "随机文本" -> None (需要 LLM)
```

### 4.3 回退识别 (TestFallbackRecognition)
```python
def test_fallback_order():
    """测试包含'订单'时的回退识别"""
    # 当 LLM 不可用时，使用关键词回退

def test_fallback_default():
    """测试默认回退到 FAQ"""
```

### 4.4 完整识别流程 (TestRecognizeIntent)
```python
def test_recognize_uses_rules_first():
    """测试优先使用规则匹配"""
    # 规则匹配成功 -> 不调用 LLM
    # 规则匹配失败 -> 调用 LLM
```

**设计理念**：
- **规则优先**：快速响应常见情况
- **回退机制**：LLM 不可用时仍能工作
- **性能优化**：避免不必要的 API 调用

---

## 5. `test_integration.py` - 集成测试（35 个测试）

**作用**：测试多个模块协同工作的完整流程

**测试类别**：

### 5.1 脚本解析 (TestScriptParsing)
```python
def test_parse_greeting_script():
    """测试解析 greeting.dsl"""
    # 验证包含 GREETING 和 GOODBYE 意图

def test_parse_faq_script():
    """测试解析 faq.dsl"""
    # 验证包含 ASK $var 新语法

def test_parse_order_script():
    """测试解析 order.dsl"""
    # 验证包含 ORDER_QUERY 和 ORDER_DETAIL

def test_parse_cancel_script():
    """测试解析 cancel.dsl"""
    # 验证包含 ORDER_CANCEL 和 BATCH_CANCEL
```

### 5.2 脚本执行 (TestScriptExecution)
```python
def test_greeting_flow():
    """测试问候流程执行"""
    # 启动 GREETING -> 显示欢迎信息 -> 等待输入

def test_order_query_flow():
    """测试订单查询流程执行"""
    # 启动 ORDER_QUERY -> 输入订单号 -> 查询结果

def test_faq_flow():
    """测试 FAQ 流程执行"""
    # 启动 FAQ -> 选择问题 -> 显示答案
```

### 5.3 意图到脚本 (TestIntentToScriptFlow)
```python
def test_greeting_intent_to_script():
    """测试从意图识别到脚本执行"""
    # "你好" -> GREETING -> 执行问候脚本

def test_order_intent_to_script():
    """测试订单查询意图"""
    # "查询订单" -> ORDER_QUERY -> 执行订单查询脚本
```

### 5.4 对话流程 (TestConversationFlow)
```python
def test_complete_order_query_conversation():
    """测试完整的订单查询对话"""
    # 启动 -> 输入订单号 -> 显示结果 -> 后续操作

def test_complete_greeting_conversation():
    """测试完整的问候对话"""
    # 启动 -> 选择菜单 -> 自动切换脚本
```

### 5.5 边界情况 (TestEdgeCases)
```python
def test_empty_input():
    """测试空输入处理"""

def test_special_characters_in_input():
    """测试特殊字符输入"""
    # "Hello! @#$%" -> 正确处理

def test_chinese_input():
    """测试中文输入"""
    # "你好，世界！" -> 正确处理

def test_nested_conditions():
    """测试嵌套条件"""
    # IF { IF { ... } } -> 正确执行
```

### 5.6 解析器边界情况 (TestParserEdgeCases)
```python
def test_multiline_string():
    """测试多行字符串"""
    # SAY "Line 1\nLine 2\nLine 3"

def test_single_quotes_string():
    """测试单引号字符串"""
    # SAY 'Hello'

def test_deeply_nested_if():
    """测试深度嵌套的 IF"""
    # IF { IF { IF { ... } } }
```

### 5.7 运行时边界情况 (TestRuntimeEdgeCases)
```python
def test_undefined_variable_in_say():
    """测试未定义变量"""
    # SAY "$undefined" -> 保持 "$undefined"

def test_multiple_goto_jumps():
    """测试多次 GOTO 跳转"""
    # 验证不会无限循环

def test_case_insensitive_contains():
    """测试 CONTAINS 忽略大小写"""
    # "Hello" CONTAINS "HELLO" -> True
```

**设计理念**：
- **端到端测试**：覆盖从输入到输出的完整路径
- **真实场景**：使用实际的 DSL 脚本和对话流程
- **健壮性**：测试各种边界情况和异常输入

---

**作用**：验证之前修复的 bug 不会再次出现

**测试内容**：

```python
def test_faq_with_initial_input(runtime):
    """测试 FAQ 处理初始输入"""
    # Bug: 之前 FAQ 需要两次输入
    # Fix: 现在使用 ASK $var 语法，一次输入即可

def test_faq_number_selection(runtime):
    """测试 FAQ 菜单数字选择"""
    # Bug: 之前输入 "12345" 误匹配快递时效（CONTAINS "1"）
    # Fix: 现在使用精确匹配（$topic == "1"）

def test_order_query_expedited_flow(runtime):
    """测试订单查询加急流程"""
    # Bug: 之前嵌套 ASK/LISTEN 处理不正确
    # Fix: 现在 pending_block 机制正确处理

def test_intent_interrupt(runtime, recognizer):
    """测试意图中断"""
    # Bug: 之前在对话中无法切换意图
    # Fix: 现在检测新意图并重置流程
```

**设计理念**：
- **防止回归**：确保修复的 bug 不会再次出现
- **持续集成**：每次提交都运行这些测试
- **文档化**：测试即文档，说明之前的问题

---

## 7. `test_intent_interrupt.py` - 意图中断测试（3 个测试）

**作用**：测试对话过程中意图切换的场景

**测试内容**：

```python
def test_interrupt_triggers_for_explicit_greeting(runtime, recognizer):
    """测试明确的问候语触发中断"""
    # 在 ORDER_QUERY 中说 "你好" -> 重启 GREETING

def test_numeric_input_does_not_interrupt(runtime, recognizer):
    """测试数字输入不触发中断"""
    # 在 ORDER_QUERY 中输入 "12345" -> 不触发中断

def test_manual_support_detection(runtime, recognizer):
    """测试人工客服检测"""
    # 在任何对话中说 "人工" -> 切换到 MANUAL_SUPPORT
```

**设计理念**：
- **用户体验**：允许用户随时切换话题
- **智能判断**：区分新意图和当前对话的回答
- **灵活性**：支持多种中断场景

---

## 测试统计

| 测试文件 | 测试数量 | 覆盖范围 |
|---------|---------|---------|
| test_parser.py | 19 | DSL 语法解析 |
| test_runtime.py | 23 | DSL 执行引擎 |
| test_intent.py | 17 | 意图识别 |
| test_integration.py | 35 | 端到端集成 |
| test_intent_interrupt.py | 3 | 意图中断 |
| **总计** | **全栈覆盖** |

---

## 运行测试

### 运行所有测试
```bash
python -m pytest tests/ -v
```

### 运行单个测试文件
```bash
python -m pytest tests/test_parser.py -v
```

### 运行特定测试
```bash
python -m pytest tests/test_parser.py::TestBasicParsing::test_simple_intent -v
```

### 查看覆盖率
```bash
python -m pytest tests/ --cov=interpreter --cov-report=html
```

### 快速运行（并行）
```bash
python -m pytest tests/ -n auto
```

---

## 测试设计原则

### 1. 单元测试（Unit Tests）
- **范围**：test_parser.py, test_runtime.py, test_intent.py
- **特点**：测试单个模块的单个功能
- **速度**：快（< 1秒）
- **目的**：快速定位 bug

### 2. 集成测试（Integration Tests）
- **范围**：test_integration.py
- **特点**：测试多个模块协同工作
- **速度**：中等（< 5秒）
- **目的**：验证模块间接口

### 3. 回归测试（Regression Tests）
- **范围**：test_all_fixes.py
- **特点**：验证修复的 bug 不再出现
- **速度**：快（< 1秒）
- **目的**：防止功能退化

### 4. 边界测试（Edge Case Tests）
- **范围**：所有文件中的 TestEdgeCases 类
- **特点**：测试异常输入和极端情况
- **速度**：快（< 1秒）
- **目的**：提高健壮性

---

## 测试金字塔

```
        /\
       /  \  集成测试 (35)
      /____\
     /      \
    /  边界  \ 回归测试 (4) + 意图中断 (3)
   /________\
  /          \
 /  单元测试  \ 单元测试 (59)
/______________\
```

- **底层**：大量单元测试（快速、精准）
- **中层**：适量集成测试（全面、可靠）
- **顶层**：少量回归测试（防护、保障）

---

## 持续集成（CI）

建议在 CI 流程中：
1. 每次提交自动运行所有测试
2. 测试失败时阻止合并
3. 定期生成覆盖率报告
4. 性能测试（确保测试运行时间 < 5秒）

---

**测试即文档，测试即规范！**

通过这 97 个测试，我们确保：
- ✅ DSL 语法正确解析
- ✅ 运行时逻辑正确执行
- ✅ 意图识别准确可靠
- ✅ 端到端流程流畅
- ✅ Bug 修复不会回归
- ✅ 边界情况得到处理
