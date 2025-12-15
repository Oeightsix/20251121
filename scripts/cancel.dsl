# 订单取消流程
# 支持取消订单、退款申请、取消原因记录

INTENT "ORDER_CANCEL" {
    SAY "好的，我来帮您处理订单取消。"

    @get_order_id
    ASK $order_id "请输入要取消的订单号"

    IF $order_id == "" {
        SAY "订单号不能为空，请重新输入。"
        GOTO get_order_id
    }

    # 查询订单状态
    SAY "正在查询订单 $order_id 的状态..."
    CALL query_order($order_id)

    @confirm_cancel
    ASK $reason "确认要取消订单 $order_id 吗？\n请输入取消原因：\n  1. 不想要了\n  2. 买错了\n  3. 价格变动\n  4. 其他原因\n  （输入'放弃'可返回）"

    # 仅在用户明确表示不取消时才退出
    IF $reason CONTAINS "放弃" OR $reason CONTAINS "不取消" OR $reason CONTAINS "不用取消" OR $reason CONTAINS "算了" OR $reason CONTAINS "先不" {
        SAY "好的，已放弃取消操作。"
        END "如需其他帮助，请重新发起咨询。"
    }

    # 记录取消原因
    IF $reason CONTAINS "1" OR $reason CONTAINS "不想" {
        SET $cancel_reason = "不想要了"
    } ELIF $reason CONTAINS "2" OR $reason CONTAINS "买错" {
        SET $cancel_reason = "买错了"
    } ELIF $reason CONTAINS "3" OR $reason CONTAINS "价格" {
        SET $cancel_reason = "价格变动"
    } ELSE {
        SET $cancel_reason = $reason
    }

    SAY "取消原因已记录：$cancel_reason"

    @final_confirm
    ASK $final "【重要确认】订单取消后，优惠券等权益将失效且无法恢复。\n确认取消吗？（确认/放弃）"

    IF $final CONTAINS "确认" OR $final CONTAINS "是" OR $final CONTAINS "好" {
        CALL cancel_order($order_id)
        SAY "【取消成功】"
        SAY "订单 $order_id 已取消，原因：$cancel_reason"
        SAY "退款将在 1-3 个工作日内原路返回。"
        SAY ""
        SAY "温馨提示："
        SAY "- 如使用优惠券，将在 24 小时内返还"
        SAY "- 积分返还需 3-5 个工作日"
        END "取消流程完成。感谢您的理解，期待再次为您服务！"
    } ELSE {
        SAY "好的，已放弃取消操作，订单保持原状态。"
        END "如有其他问题，请随时联系我们。"
    }
}

# 批量取消（管理员功能示例）
INTENT "BATCH_CANCEL" {
    SAY "【批量取消订单】此功能仅限管理员使用。"
    ASK $password "请输入管理员密码"

    IF $password == "admin123" {
        ASK $order_ids "验证通过，请输入要批量取消的订单号，用逗号分隔"
        SAY "已提交批量取消请求，订单：$order_ids"
        SAY "系统将在后台处理，结果将通过邮件通知。"
        END "批量取消任务已创建。"
    } ELSE {
        SAY "密码错误，无权限执行此操作。"
        END "如需帮助，请联系系统管理员。"
    }
}
