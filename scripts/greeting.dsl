# 欢迎/问候脚本
# 负责开场引导与分类分流

INTENT "GREETING" {
    SAY "您好，欢迎使用智能客服小助手，很高兴为您服务"
    SAY ""
    SAY "我可以为您处理以下事项："
    SAY "  1. 常见问题（物流时效、退款说明、会员权益）"
    SAY "  2. 订单查询/查看物流"
    SAY "  3. 取消订单/申请退款"
    SAY "  4. 修改收货/售后咨询"
    SAY "  5. 其他人工帮助"
    SAY ""
    ASK "请直接输入您想了解的编号或关键字（如：查订单/退货/物流）"
    LISTEN $greeting_choice

    IF $greeting_choice CONTAINS "1" OR $greeting_choice CONTAINS "常见" OR $greeting_choice CONTAINS "FAQ" OR $greeting_choice CONTAINS "时效" {
        SAY "好的，已为您准备常见问题指南，稍后将进入 FAQ 会话。"
        END "请继续按照提示选择常见问题类别。"
    } ELIF $greeting_choice CONTAINS "2" OR $greeting_choice CONTAINS "订单" OR $greeting_choice CONTAINS "查询" OR $greeting_choice CONTAINS "物流" {
        SAY "收到，正在为您切换到订单查询流程，请准备好订单号。"
        END "即将进入订单查询脚本。"
    } ELIF $greeting_choice CONTAINS "3" OR $greeting_choice CONTAINS "取消" OR $greeting_choice CONTAINS "退款" OR $greeting_choice CONTAINS "退货" {
        SAY "了解，马上为您转到取消/退款流程。"
        END "即将进入取消订单脚本。"
    } ELIF $greeting_choice CONTAINS "4" OR $greeting_choice CONTAINS "修改" OR $greeting_choice CONTAINS "售后" OR $greeting_choice CONTAINS "地址" {
        SAY "好的，我会记录您的售后诉求并提供引导。"
        END "售后需求已记录，请稍候继续操作。"
    } ELIF $greeting_choice CONTAINS "5" OR $greeting_choice CONTAINS "人工" OR $greeting_choice CONTAINS "客服" {
        SAY "我将为您转接人工客服，请稍候……"
        END "人工客服稍后加入，请保持通讯畅通。"
    } ELSE {
        SAY "暂时没有识别您的需求，您可以输入：订单/取消/物流/人工 等关键词。"
        ASK "是否需要我为您转接人工客服？（是/否）"
        LISTEN $greeting_choice
        IF $greeting_choice CONTAINS "是" OR $greeting_choice CONTAINS "好" {
            SAY "好的，已为您排队人工客服，请耐心等待。"
            END "人工客服稍后接入，请保持电话/聊天畅通。"
        } ELSE {
            SAY "没关系，您可以继续输入具体问题，我会随时为您解答。"
            END "感谢咨询，期待再次为您服务。"
        }
    }
}

# 告别脚本
INTENT "GOODBYE" {
    SAY "感谢您的咨询。"
    SAY ""
    SAY "如需更多帮助，可以随时联系："
    SAY "  - 智能客服 7x24 小时在线"
    SAY "  - 客服热线：400-123-4567（9:00-21:00）"
    SAY "  - 官方邮箱：service@example.com"
    END "祝您生活愉快，再见！"
}

# 人工客服占位脚本
INTENT "MANUAL_SUPPORT" {
    SAY "好的，我马上为您转接人工客服。"
    SAY "人工客服工作时间：9:00-21:00，如遇离线会尽快回拨。"
    SAY "您可以保持手机畅通，我们也会通过短信/消息通知结果。"
    END "转接中，请稍候人工客服的答复。"
}
