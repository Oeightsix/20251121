# 基于 DSL 的多业务智能客服代理系统

本项目实现了一个智能客服机器人系统，使用自定义的领域特定语言 (DSL) 来描述客服对话流程，并结合大语言模型进行意图识别。README 汇总了关键特性、运行方式与开发指南，帮助你快速启动与二次开发。

## 功能特性

- **自定义 DSL**：专为客服场景设计的脚本语言，支持变量、条件分支、循环等
- **DSL 解析器**：完整的词法分析和语法分析器，支持丰富的语法结构
- **脚本执行器**：运行时引擎，支持状态管理、函数调用、用户交互
- **意图识别**：基于规则和 LLM API 的混合意图识别系统
- **多业务场景**：预置 FAQ、订单查询、订单取消、问候等多个业务脚本
- **完善测试**：包含单元测试、集成测试，覆盖解析器、运行时、意图识别

## 目录结构

```
project/
├── main.py                  # 主程序入口
├── dsl_grammar.md           # DSL 语法规范文档
├── requirements.txt         # Python 依赖
├── README.md                # 项目说明
│
├── interpreter/             # 解释器模块
│   ├── __init__.py
│   ├── dsl_parser.py        # DSL 解析器（词法分析 + 语法分析）
│   ├── dsl_runtime.py       # DSL 运行时引擎
│   └── llm_intent.py        # LLM 意图识别模块
│
├── scripts/                 # DSL 脚本文件
│   ├── greeting.dsl         # 问候/欢迎流程
│   ├── faq.dsl              # 常见问题解答
│   ├── order.dsl            # 订单查询流程
│   └── cancel.dsl           # 订单取消流程
│
└── tests/                   # 测试文件
    ├── test_parser.py       # 解析器测试
    ├── test_runtime.py      # 运行时测试
    ├── test_intent.py       # 意图识别测试
    └── test_integration.py  # 集成测试
```

## 快速开始

1. **安装依赖**（推荐使用虚拟环境）：

   ```bash
   pip install -r requirements.txt
   ```

2. **运行主程序**：

   ```bash
   python main.py
   ```

3. **启动 Web 前端**：

   ```bash
   # 启动 FastAPI 服务 (默认 http://127.0.0.1:8000/web/)
   uvicorn web_app:app --reload
   ```

   浏览器打开 `http://127.0.0.1:8000/web/` 即可体验图形化聊天界面。

> 提示：`requirements.txt` 同时覆盖后端和前端的依赖，如需前端 UI 调试可在 `frontend/` 目录内进一步开发。

### 运行测试

```bash
# 运行所有测试
python -m pytest tests/ -v

# 或针对特定模块
python -m pytest tests/test_parser.py -v
python -m pytest tests/test_runtime.py -v
python -m pytest tests/test_integration.py -v
```

## DSL 语法概述

本项目的 DSL 专为智能客服对话流程设计，详细语法规范请参见 [dsl_grammar.md](dsl_grammar.md)。

### 基本结构

```
INTENT "意图名称" {
    SAY "机器人说的话"
    ASK "机器人提问"
    LISTEN $变量名
    SET $变量 = "值"
    IF 条件 { ... } ELSE { ... }
    GOTO 标签
    @标签
    END "结束语"
}
```

### 示例脚本

```
INTENT "ORDER_QUERY" {
    SAY "好的，我来帮您查询订单。"

    @get_order_id
    ASK "请输入订单号"
    LISTEN $order_id

    IF $order_id == "" {
        SAY "订单号不能为空"
        GOTO get_order_id
    }

    CALL query_order($order_id)
    END "查询完成，感谢使用！"
}
```

## 模块说明

### 解析器 (dsl_parser.py)

- **Lexer**: 词法分析器，将源代码转换为 Token 序列
- **Parser**: 语法分析器，将 Token 序列转换为 AST
- **DSLParser**: 主解析器类，提供 `parse()` 和 `parse_file()` 方法

### 运行时 (dsl_runtime.py)

- **DSLRuntime**: 运行时引擎
  - 执行 AST 中的各种语句
  - 管理变量和对话状态
  - 提供内置函数（query_order, cancel_order 等）
  - 支持自定义函数注册

### 意图识别 (llm_intent.py)

- **LLMIntentRecognizer**: 意图识别器
  - 基于规则的快速识别
  - 基于 LLM API 的智能识别
  - 回退机制确保总是返回有效意图

## 支持的意图

| 意图 | 触发关键词 | 说明 |
|------|------------|------|
| GREETING | 你好、hello、hi | 问候对话 |
| FAQ | 快递、时效、售后、发票 | 常见问题 |
| ORDER_QUERY | 查订单、物流、我的订单 | 订单查询 |
| ORDER_CANCEL | 取消订单、退款 | 订单取消 |
| GOODBYE | 再见、bye、结束 | 结束对话 |

## 内置函数

| 函数 | 参数 | 说明 |
|------|------|------|
| query_order | order_id | 查询订单状态 |
| cancel_order | order_id | 取消订单 |
| get_delivery_info | topic | 获取快递信息 |
| get_faq_answer | question | 获取 FAQ 答案 |
| format_time | - | 获取当前时间 |

## 测试覆盖

- **test_parser.py**：词法分析、语法分析、各种语句解析
- **test_runtime.py**：语句执行、变量管理、条件分支、函数调用
- **test_intent.py**：规则识别、LLM 识别、回退机制
- **test_integration.py**：完整对话流程、脚本解析执行

## 开发与调试建议

- **DSL 调试**：修改 `scripts/` 下的 DSL 文件后，可使用 `python main.py --script scripts/your.dsl` 快速验证。
- **扩展意图识别**：在 `interpreter/llm_intent.py` 中新增规则或替换 LLM 调用，以适配自定义业务。
- **内置函数扩展**：在 `interpreter/dsl_runtime.py` 中注册新的函数，即可在 DSL 中直接调用。
- **前端联调**：FastAPI 默认暴露 `/web/` 页面与 `/chat` API，可在 `frontend/` 中按需迭代 UI。

## 环境要求

- Python 3.8+
- pytest (测试框架)
- requests (HTTP 请求库)

## 配置

API 密钥可通过环境变量设置：

```bash
export DOUBAO_API_KEY="your_api_key"
```

## 许可证

本项目仅用于教学和学习目的。
