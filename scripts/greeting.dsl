# 欢迎/问候脚本
# 负责开场引导与分类分流

INTENT "GREETING" {
    SAY "您好，欢迎使用智能客服小助手，很高兴为您服务"
    SAY ""
    SAY "我可以为您处理以下事项："
    SAY "  1. 会员权益 / 优惠活动"
    SAY "  2. 订单查询 / 查看物流"
    SAY "  3. 取消订单 / 申请退款"
    SAY "  4. 售后服务 / 修改收货信息"
    SAY "  5. 其他人工帮助"
    SAY ""
    ASK "请直接输入您想了解的编号或关键字（如：查订单/退货/物流）"
    LISTEN $greeting_choice

    IF $greeting_choice CONTAINS "1" OR $greeting_choice CONTAINS "会员" OR $greeting_choice CONTAINS "优惠" OR $greeting_choice CONTAINS "积分" OR $greeting_choice CONTAINS "活动" {
        SET $__auto_intent = "FAQ"
        SAY "好的，为您切换到会员与优惠相关的问题脚本。"
        END "FAQ 会话即将开始，请直接输入想了解的会员或活动问题。"
    } ELIF $greeting_choice CONTAINS "2" OR $greeting_choice CONTAINS "订单" OR $greeting_choice CONTAINS "查询" OR $greeting_choice CONTAINS "物流" OR $greeting_choice CONTAINS "包裹" {
        SET $__auto_intent = "ORDER_QUERY"
        SAY "收到，已为您切换到订单查询流程。"
        END "请直接输入订单号，我会立即为您查询。"
    } ELIF $greeting_choice CONTAINS "3" OR $greeting_choice CONTAINS "取消" OR $greeting_choice CONTAINS "退款" OR $greeting_choice CONTAINS "退货" {
        SET $__auto_intent = "ORDER_CANCEL"
        SAY "了解，马上进入取消/退款流程。"
        END "请提供需要取消的订单号。"
    } ELIF $greeting_choice CONTAINS "4" OR $greeting_choice CONTAINS "售后" OR $greeting_choice CONTAINS "维修" OR $greeting_choice CONTAINS "地址" OR $greeting_choice CONTAINS "改" {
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
