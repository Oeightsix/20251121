# DSL 语法规范

智能客服机器人领域特定语言 (DSL) 语法定义

## 目录

1. [概述](#概述)
2. [词法规则](#词法规则)
3. [语法规则](#语法规则-bnf)
4. [语句详解](#语句详解)
5. [条件表达式](#条件表达式)
6. [内置函数](#内置函数)
7. [使用示例](#使用示例)

---

## 概述

本 DSL 专为定义智能客服机器人的对话流程而设计，支持：
- 多意图处理流程定义
- 变量存储与插值
- 条件分支 (IF/ELIF/ELSE)
- 多分支选择 (SWITCH/CASE)
- 标签跳转 (GOTO)
- 内置函数调用
- 用户输入监听

---

## 词法规则

### 关键字

```
INTENT    SAY       ASK       LISTEN    SET       IF
ELIF      ELSE      GOTO      END       CALL      AND
OR        NOT       CONTAINS  SWITCH    CASE      DEFAULT
```

### 词法单元

```
STRING      ::= '"' <任意字符>* '"'           # 双引号字符串
            |   "'" <任意字符>* "'"           # 单引号字符串
NUMBER      ::= [0-9]+ ('.' [0-9]+)?          # 整数或浮点数
VAR         ::= '$' IDENT                      # 变量引用
LABEL       ::= '@' IDENT                      # 标签定义
IDENT       ::= [a-zA-Z_][a-zA-Z0-9_]*        # 标识符
COMMENT     ::= '#' <任意字符>* '\n'           # 单行注释
```

### 运算符

```
==          # 相等
!=          # 不等
>           # 大于
<           # 小于
>=          # 大于等于
<=          # 小于等于
CONTAINS    # 字符串包含
AND         # 逻辑与
OR          # 逻辑或
NOT         # 逻辑非
```

---

## 语法规则 (BNF)

```bnf
<program>       ::= { <intent_block> }

<intent_block>  ::= 'INTENT' STRING '{' { <statement> } '}'

<statement>     ::= <say_stmt>
                |   <ask_stmt>
                |   <listen_stmt>
                |   <set_stmt>
                |   <if_stmt>
                |   <switch_stmt>
                |   <goto_stmt>
                |   <label_stmt>
                |   <call_stmt>
                |   <end_stmt>

<say_stmt>      ::= 'SAY' STRING

<ask_stmt>      ::= 'ASK' STRING

<listen_stmt>   ::= 'LISTEN' VAR

<set_stmt>      ::= 'SET' VAR '=' <expression>

<if_stmt>       ::= 'IF' <condition> '{' { <statement> } '}'
                    { 'ELIF' <condition> '{' { <statement> } '}' }
                    [ 'ELSE' '{' { <statement> } '}' ]

<switch_stmt>   ::= 'SWITCH' VAR '{'
                    { 'CASE' STRING '{' { <statement> } '}' }
                    [ 'DEFAULT' '{' { <statement> } '}' ]
                    '}'

<goto_stmt>     ::= 'GOTO' IDENT

<label_stmt>    ::= LABEL

<call_stmt>     ::= 'CALL' IDENT '(' [ <arg_list> ] ')'

<end_stmt>      ::= 'END' STRING

<arg_list>      ::= <expression> { ',' <expression> }

<condition>     ::= <or_expr>

<or_expr>       ::= <and_expr> { 'OR' <and_expr> }

<and_expr>      ::= <not_expr> { 'AND' <not_expr> }

<not_expr>      ::= 'NOT' <not_expr>
                |   <comparison>

<comparison>    ::= <primary> <comp_op> <primary>
                |   <primary>

<comp_op>       ::= '==' | '!=' | '>' | '<' | '>=' | '<=' | 'CONTAINS'

<expression>    ::= <primary>

<primary>       ::= VAR
                |   STRING
                |   NUMBER
                |   IDENT
                |   '(' <condition> ')'
```

---

## 语句详解

### 1. INTENT - 意图定义

定义一个意图处理流程。

**语法：**
```
INTENT "意图名称" {
    <语句列表>
}
```

**示例：**
```
INTENT "ORDER_QUERY" {
    SAY "好的，我来帮您查询订单。"
    # ... 其他语句
}
```

### 2. SAY - 输出文本

机器人输出文本，不等待用户响应。

**语法：**
```
SAY "输出的文本内容"
```

**示例：**
```
SAY "您好，欢迎使用智能客服！"
SAY "您的订单号是：$order_id"    # 支持变量插值
```

### 3. ASK - 提问并等待输入

机器人提问并等待用户输入。

**语法：**
```
ASK "问题内容"
```

**示例：**
```
ASK "请输入您的订单号"
```

### 4. LISTEN - 监听用户输入

等待用户输入并存储到变量。

**语法：**
```
LISTEN $变量名
```

**示例：**
```
ASK "请输入订单号"
LISTEN $order_id
SAY "您输入的订单号是：$order_id"
```

### 5. SET - 设置变量

设置变量的值。

**语法：**
```
SET $变量名 = 值
```

**示例：**
```
SET $name = "张三"
SET $count = 42
SET $status = $user_input
```

### 6. IF/ELIF/ELSE - 条件分支

根据条件执行不同的代码块。

**语法：**
```
IF <条件> {
    <语句列表>
} ELIF <条件> {
    <语句列表>
} ELSE {
    <语句列表>
}
```

**示例：**
```
IF $choice == "1" {
    SAY "您选择了选项 1"
} ELIF $choice == "2" {
    SAY "您选择了选项 2"
} ELSE {
    SAY "未识别的选项"
}
```

### 7. SWITCH/CASE - 多分支选择

根据变量值执行不同分支。

**语法：**
```
SWITCH $变量名 {
    CASE "值1" {
        <语句列表>
    }
    CASE "值2" {
        <语句列表>
    }
    DEFAULT {
        <语句列表>
    }
}
```

**示例：**
```
SWITCH $service_type {
    CASE "查询" {
        SAY "正在为您查询..."
    }
    CASE "取消" {
        SAY "正在处理取消请求..."
    }
    DEFAULT {
        SAY "请选择有效的服务类型"
    }
}
```

### 8. GOTO - 跳转到标签

跳转到指定标签位置继续执行。

**语法：**
```
GOTO 标签名
```

**示例：**
```
@start
SAY "请输入选项"
LISTEN $choice
IF $choice == "" {
    SAY "输入不能为空"
    GOTO start
}
```

### 9. @label - 定义标签

定义一个跳转标签。

**语法：**
```
@标签名
```

**示例：**
```
@main_menu
SAY "主菜单"
# ...
GOTO main_menu    # 跳转回标签位置
```

### 10. CALL - 调用函数

调用内置函数或自定义函数。

**语法：**
```
CALL 函数名(参数1, 参数2, ...)
```

**示例：**
```
CALL query_order($order_id)
CALL cancel_order($order_id)
```

### 11. END - 结束对话

结束当前对话流程并输出结束语。

**语法：**
```
END "结束语"
```

**示例：**
```
END "感谢您的咨询，再见！"
```

---

## 条件表达式

### 比较运算符

| 运算符 | 说明 | 示例 |
|--------|------|------|
| `==` | 相等（字符串忽略大小写） | `$name == "张三"` |
| `!=` | 不等 | `$status != "完成"` |
| `>` | 大于 | `$count > 10` |
| `<` | 小于 | `$price < 100` |
| `>=` | 大于等于 | `$age >= 18` |
| `<=` | 小于等于 | `$score <= 60` |
| `CONTAINS` | 字符串包含（忽略大小写） | `$input CONTAINS "订单"` |

### 逻辑运算符

| 运算符 | 说明 | 示例 |
|--------|------|------|
| `AND` | 逻辑与 | `$a == "1" AND $b == "2"` |
| `OR` | 逻辑或 | `$x CONTAINS "是" OR $x CONTAINS "确认"` |
| `NOT` | 逻辑非 | `NOT $flag == "true"` |

### 复合条件示例

```
# 多条件组合
IF $input CONTAINS "取消" AND $status == "待发货" {
    SAY "可以取消订单"
}

# 或条件
IF $choice == "1" OR $choice CONTAINS "查询" {
    SAY "开始查询..."
}
```

---

## 内置函数

### query_order(order_id)

查询订单状态。

**参数：**
- `order_id`: 订单号（字符串）

**返回：** 订单状态描述文本

**示例：**
```
CALL query_order($order_id)
```

### cancel_order(order_id)

取消订单。

**参数：**
- `order_id`: 订单号（字符串）

**返回：** 取消结果描述文本

**示例：**
```
CALL cancel_order($order_id)
```

### get_delivery_info(topic)

获取快递信息。

**参数：**
- `topic`: 查询主题（时效/费用/范围）

**返回：** 相关信息文本

### get_faq_answer(question)

获取 FAQ 答案。

**参数：**
- `question`: 用户问题

**返回：** FAQ 答案文本

### format_time()

获取当前格式化时间。

**参数：** 无

**返回：** 格式化的时间字符串 (YYYY-MM-DD HH:MM:SS)

---

## 使用示例

### 示例 1：简单问候

```
INTENT "GREETING" {
    SAY "您好！我是智能客服小助手。"
    SAY "请问有什么可以帮您？"
    ASK "请输入您的问题"
    LISTEN $question
    SAY "您的问题是：$question"
    END "感谢咨询，再见！"
}
```

### 示例 2：订单查询流程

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

    ASK "还需要其他帮助吗？（是/否）"
    LISTEN $continue

    IF $continue CONTAINS "是" {
        GOTO get_order_id
    }

    END "查询完成，感谢使用！"
}
```

### 示例 3：多条件分支

```
INTENT "SERVICE_MENU" {
    ASK "请选择服务类型：\n1. 订单查询\n2. 退款申请\n3. 其他问题"
    LISTEN $choice

    IF $choice == "1" OR $choice CONTAINS "查询" {
        SAY "正在转到订单查询服务..."
    } ELIF $choice == "2" OR $choice CONTAINS "退款" {
        SAY "正在转到退款申请服务..."
    } ELSE {
        SAY "正在转到人工客服..."
    }

    END "服务结束"
}
```

### 示例 4：SWITCH 多分支

```
INTENT "RATING" {
    ASK "请对本次服务评分（好评/中评/差评）"
    LISTEN $rating

    SWITCH $rating {
        CASE "好评" {
            SAY "感谢您的好评！我们会继续努力！"
        }
        CASE "中评" {
            SAY "感谢您的反馈，我们会改进服务。"
        }
        CASE "差评" {
            SAY "非常抱歉给您带来不好的体验。"
            ASK "请问可以告诉我们哪里需要改进吗？"
            LISTEN $feedback
            SAY "感谢您的建议：$feedback"
        }
        DEFAULT {
            SAY "感谢您的评价！"
        }
    }

    END "评价完成，谢谢！"
}
```

---

## 变量说明

### 用户定义变量

使用 `SET` 语句或 `LISTEN` 语句创建的变量，以 `$` 开头引用：

```
SET $name = "张三"
LISTEN $user_input
SAY "Hello, $name"
```

### 系统变量

| 变量名 | 说明 |
|--------|------|
| `$_input` | 最后一次用户输入 |
| `$_result` | 最后一次函数调用的返回值 |

### 变量插值

在字符串中使用 `$变量名` 进行变量插值：

```
SET $name = "张三"
SAY "您好，$name！"           # 输出：您好，张三！
SAY "订单 $order_id 已查询"   # 输出：订单 12345 已查询
```

---

## 注释

使用 `#` 开头的单行注释：

```
# 这是一个注释
INTENT "TEST" {
    SAY "Hello"    # 行尾注释
    END "Bye"
}
```

---

## 错误处理

解析器和运行时会抛出以下错误：

| 错误类型 | 说明 |
|----------|------|
| `DSLParseError` | 语法解析错误，包含行号信息 |
| `DSLRuntimeError` | 运行时错误，如未知函数调用 |

### 常见错误

1. **未定义的意图**
   ```
   [ERROR] Intent `UNKNOWN` not defined.
   ```

2. **未找到标签**
   ```
   [ERROR] Label `invalid_label` not found.
   ```

3. **未知函数**
   ```
   [ERROR] Function `unknown_func` not found.
   ```

---

## 脚本文件组织

建议将不同业务场景的脚本分开存放：

```
scripts/
├── greeting.dsl     # 问候/欢迎流程
├── faq.dsl          # 常见问题解答
├── order.dsl        # 订单查询相关
└── cancel.dsl       # 订单取消相关
```

每个 `.dsl` 文件可包含多个相关的 INTENT 定义。
