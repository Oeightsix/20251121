# 订单查询流程
# 支持订单状态查询、物流追踪、预计送达时间等

INTENT "ORDER_QUERY" {
    SAY "好的，我来帮您查询订单信息。"

    # 如果用户一开始就表达取消/退款意图，直接切换到取消流程
    IF $_input CONTAINS "取消" OR $_input CONTAINS "退货" OR $_input CONTAINS "退款" {
        SAY "检测到您想取消订单，将为您切换到取消/退款流程。"
        SET $__auto_intent = "ORDER_CANCEL"
        END "即将进入取消订单流程。"
    }

    @get_order_id
    ASK $order_id "请输入您的订单号（示例：12345）"

    # 验证订单号格式
    IF $order_id == "" {
        SAY "订单号不能为空。"
        GOTO get_order_id
    }

    # 查询订单
    SAY "正在查询订单 $order_id ..."
    CALL query_order($order_id)

    @after_query
    ASK "请问您还需要什么帮助？\n  1. 查询其他订单\n  2. 修改收货地址\n  3. 催单/加急\n  4. 结束咨询"
    LISTEN $next_action

    IF $next_action CONTAINS "查询" OR $next_action CONTAINS "其他" OR $next_action CONTAINS "1" {
        GOTO get_order_id
    }

    ELIF $next_action CONTAINS "地址" OR $next_action CONTAINS "修改" OR $next_action CONTAINS "2" {
        SAY "【修改收货地址】"
        SAY "- 未发货订单：可在订单详情页直接修改"
        SAY "- 已发货订单：请联系快递员或致电客服修改"
        SAY "- 客服热线：400-123-4567"
        GOTO after_query
    }

    ELIF $next_action CONTAINS "催" OR $next_action CONTAINS "加急" OR $next_action CONTAINS "3" {
        SAY "【催单服务】"
        SAY "已为您提交催单申请，订单 $order_id 将优先处理。"
        SAY "加急费用：10 元/单（偏远地区 20 元）"
        ASK "是否确认加急？（是/否）"
        LISTEN $confirm_urgent
        IF $confirm_urgent CONTAINS "是" OR $confirm_urgent CONTAINS "确认" {
            SAY "加急申请已提交！预计可提前 1-2 天送达。"
        } ELSE {
            SAY "好的，已取消加急申请。"
        }
        GOTO after_query
    }

    ELIF $next_action CONTAINS "快递" OR $next_action CONTAINS "物流" OR $next_action CONTAINS "几天" OR $next_action CONTAINS "多久" {
        SAY "【快递时效说明】"
        SAY "- 普通快递：3-5 个工作日送达"
        SAY "- 加急快递：1-2 个工作日送达"
        SAY "- 同城配送：当日达或次日达"
        SAY "- 偏远地区：可能延长 1-2 天"
        GOTO after_query
    }

    ELIF $next_action CONTAINS "人工" OR $next_action CONTAINS "客服" OR $next_action CONTAINS "转人工" {
        SAY "好的，我为您转接人工客服，请稍候……"
        SET $__auto_intent = "MANUAL_SUPPORT"
        END "正在为您排队人工客服。"
    }

    ELIF $next_action CONTAINS "取消" OR $next_action CONTAINS "退货" OR $next_action CONTAINS "退款" {
        SAY "收到，已为您切换到取消/退款流程。"
        SET $__auto_intent = "ORDER_CANCEL"
        END "即将为您处理取消申请，请稍候。"
    }

    ELIF $next_action CONTAINS "结束" OR $next_action CONTAINS "没有" OR $next_action CONTAINS "4" {
        END "订单查询服务结束。感谢使用，祝您生活愉快！"
    }

    ELSE {
        SAY "抱歉，没有理解您的选择。"
        GOTO after_query
    }
}

# 订单详情查询（子流程）
INTENT "ORDER_DETAIL" {
    ASK "请输入订单号查看详情"
    LISTEN $order_id
    CALL query_order($order_id)
    END "查询完成。感谢使用！"
}
