# 欢迎/打招呼流程
# 处理用户的问候语，介绍机器人功能

INTENT "GREETING" {
    SAY "您好！我是智能客服小助手，很高兴为您服务！"
    SAY ""
    SAY "我可以帮您处理以下事务："
    SAY "  1. 常见问题解答（FAQ）"
    SAY "  2. 订单查询"
    SAY "  3. 订单取消/退款"
    SAY "  4. 物流追踪"
    SAY "  5. 售后服务"
    SAY ""
    ASK "请问您需要什么帮助？（可直接输入问题或选择数字）"
    LISTEN $choice

    IF $choice CONTAINS "1" OR $choice CONTAINS "常见" OR $choice CONTAINS "FAQ" OR $choice CONTAINS "问题" {
        SAY "好的，正在为您转到常见问题解答..."
        END "请输入您想了解的问题，如：快递时效、退款流程、会员权益等。"
    }

    ELIF $choice CONTAINS "2" OR $choice CONTAINS "查询" OR $choice CONTAINS "订单" {
        SAY "好的，正在为您转到订单查询服务..."
        END "请提供您的订单号，我来帮您查询。"
    }

    ELIF $choice CONTAINS "3" OR $choice CONTAINS "取消" OR $choice CONTAINS "退款" {
        SAY "好的，正在为您转到订单取消服务..."
        END "请提供您想取消的订单号。"
    }

    ELIF $choice CONTAINS "4" OR $choice CONTAINS "物流" OR $choice CONTAINS "快递" {
        SAY "好的，正在为您转到物流查询服务..."
        END "请提供订单号，我来帮您追踪物流。"
    }

    ELIF $choice CONTAINS "5" OR $choice CONTAINS "售后" {
        SAY "好的，正在为您转到售后服务..."
        END "请描述您遇到的售后问题。"
    }

    ELSE {
        SAY "好的，我来帮您处理。"
        END "请详细描述您的问题，我会尽力为您解答。"
    }
}

# 再见/结束对话
INTENT "GOODBYE" {
    SAY "感谢您的咨询！"
    SAY ""
    SAY "如有其他问题，欢迎随时联系我们："
    SAY "  - 在线客服：7x24 小时"
    SAY "  - 客服热线：400-123-4567（9:00-21:00）"
    SAY "  - 官方邮箱：service@example.com"
    END "祝您生活愉快，再见！"
}
