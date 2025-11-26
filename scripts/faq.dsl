# FAQ 常见问题解答流程（聚焦会员 / 优惠 / 支付 / 发票 / 账号）
# 物流、退款等问题会自动转交给对应 DSL

INTENT "FAQ" {
    SAY "您好，我是智能客服小助手，很高兴为您服务。"
    SAY "我主要解答会员权益、优惠政策、支付与发票、账号使用等问题；若涉及订单查询或售后，会自动为您切换到专属流程。"

    @ask_topic
    ASK "请问您想了解什么？\n  1. 会员等级 / 积分权益\n  2. 优惠活动 / 折扣政策\n  3. 支付问题 / 扣款异常\n  4. 发票办理流程\n  5. 账号与 APP 使用\n  6. 其他常见问题\n  输入 0 结束当前解答"
    LISTEN $topic

    # 用户退出
    IF $topic CONTAINS "0" OR $topic CONTAINS "结束" OR $topic CONTAINS "没了" OR $topic CONTAINS "不用" {
        END "常见问题解答结束，感谢咨询！"
    }

    # 用户请求人工
    IF $topic CONTAINS "转人工" OR $topic CONTAINS "人工" OR $topic CONTAINS "客服" {
        SAY "好的，正在为您转接人工客服，请稍候..."
        SAY "人工客服工作时间：9:00-21:00"
        END "转接中，请保持通讯畅通。"
    }

    # 引导至订单查询
    IF $topic CONTAINS "物流" OR $topic CONTAINS "快件" OR $topic CONTAINS "包裹" {
        SET $__auto_intent = "ORDER_QUERY"
        SAY "物流查询由订单模块处理，正在为您切换。"
        END "请直接输入订单号，我会立即为您查询。"
    }

    # 引导至取消 / 售后
    IF $topic CONTAINS "退款" OR $topic CONTAINS "退货" OR $topic CONTAINS "售后" OR $topic CONTAINS "换货" {
        SET $__auto_intent = "ORDER_CANCEL"
        SAY "退款/售后由专门流程处理，现在为您切换。"
        END "请提供需要处理的订单号和原因。"
    }

    # 会员权益
    IF $topic CONTAINS "会员" OR $topic CONTAINS "VIP" OR $topic CONTAINS "积分" OR $topic CONTAINS "等级" OR $topic CONTAINS "1" {
        SAY "【会员等级与权益】"
        SAY "- 普通会员：消费 1 元 = 1 积分，可兑换优惠券"
        SAY "- 银卡会员：累计 2000 元，享 98 折"
        SAY "- 金卡会员：累计 5000 元，享 95 折 + 专属客服"
        SAY "- 钻石会员：累计 10000 元，享 9 折 + 优先发货"
        SAY "积分 24 个月未使用将过期，可在会员中心兑换礼品。"
        SAY "如需继续了解其他主题，请输入新编号或关键字；输入 0 结束。"
        GOTO ask_topic
    }

    # 优惠活动
    ELIF $topic CONTAINS "优惠" OR $topic CONTAINS "折扣" OR $topic CONTAINS "促销" OR $topic CONTAINS "活动" OR $topic CONTAINS "2" {
        SAY "【当前优惠活动】"
        SAY "- 新用户首单立减 10 元"
        SAY "- 满 200 减 30，满 500 减 80"
        SAY "- 会员日（每周三）95 折"
        SAY "- 限时秒杀：每日 10:00 / 20:00 准点开抢"
        SAY "可在 APP 首页 → 活动专区 查看详细规则。"
        SAY "如需其他问题，请输入新的编号或 0 结束。"
        GOTO ask_topic
    }

    # 支付问题
    ELIF $topic CONTAINS "支付" OR $topic CONTAINS "扣款" OR $topic CONTAINS "付款" OR $topic CONTAINS "3" {
        SAY "【支付常见问题】"
        SAY "- 支付失败：请检查网络或更换支付方式"
        SAY "- 重复扣款：系统会自动校对，3-5 天内原路退回"
        SAY "- 优惠未生效：请确认优惠券门槛与有效期"
        SAY "如仍有问题，可拨打 400-123-4567 联系人工财务支持。"
        SAY "如需继续，请输入新的问题或 0 结束。"
        GOTO ask_topic
    }

    # 发票问题
    ELIF $topic CONTAINS "发票" OR $topic CONTAINS "开票" OR $topic CONTAINS "4" {
        SAY "【发票申请说明】"
        SAY "- 订单完成后 30 天内可申请发票"
        SAY "- 支持电子发票（即时开具）和纸质发票（3-5 天邮寄）"
        SAY "- 可开具增值税普通/专用发票"
        SAY "【申请路径】订单详情 → 申请发票 → 选择类型 → 填写抬头 → 提交"
        SAY "如需了解其他问题，请输入新的编号或 0 结束。"
        GOTO ask_topic
    }

    # 账号 / APP 使用
    ELIF $topic CONTAINS "账号" OR $topic CONTAINS "登录" OR $topic CONTAINS "APP" OR $topic CONTAINS "5" {
        SAY "【账号与 APP 使用提示】"
        SAY "- 忘记密码：在登录页点击“忘记密码”短信验证找回"
        SAY "- 切换账号：我的 → 设置 → 账号与安全"
        SAY "- 消息通知：我的 → 通知设置，可开启物流/活动提醒"
        SAY "如需继续，输入新的问题或 0 结束。"
        GOTO ask_topic
    }

    # 其他常见问题
    ELIF $topic CONTAINS "其他" OR $topic CONTAINS "常见" OR $topic CONTAINS "6" {
        SAY "【常见问题提示】"
        SAY "- 物流/售后请直接输入“物流”或“退款”等关键词"
        SAY "- 若需要人工支持，可输入“转人工”"
        SAY "请输入新的问题或 0 结束。"
        GOTO ask_topic
    }

    # 默认处理
    ELSE {
        SAY "抱歉，我没有完全理解您的问题。"
        ASK "您可以换种表达，或选择以下常见问题：\n  1. 会员权益\n  2. 优惠活动\n  3. 支付/发票\n  4. 账号问题\n  5. 输入 转人工\n  0. 结束"
        LISTEN $retry_topic

        IF $retry_topic CONTAINS "转人工" OR $retry_topic CONTAINS "人工" OR $retry_topic CONTAINS "客服" {
            SAY "好的，正在为您转接人工客服，请稍候..."
            SAY "人工客服工作时间：9:00-21:00"
            END "转接中，请保持通讯畅通。"
        } ELIF $retry_topic CONTAINS "0" OR $retry_topic CONTAINS "结束" {
            END "常见问题解答结束，感谢咨询！"
        } ELSE {
            SET $topic = $retry_topic
            GOTO ask_topic
        }
    }
}
