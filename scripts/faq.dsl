# FAQ 常见问题解答流程
# 支持快递时效、物流状态、售后、退款等问题的智能回答

INTENT "FAQ" {
    SAY "您好，我是智能客服小助手。很高兴为您服务！"

    @ask_topic
    ASK $topic "请问您想了解什么？我可以帮您解答：\n  1. 快递时效\n  2. 物流查询\n  3. 退款售后\n  4. 发票问题\n  5. 支付问题\n  6. 会员权益\n  7. 优惠活动"

    # 快递时效相关
    IF $topic CONTAINS "快递" OR $topic CONTAINS "时效" OR $topic CONTAINS "多久" OR $topic CONTAINS "几天" OR $topic == "1" {
        SAY "【快递时效说明】"
        SAY "- 普通快递：3-5 个工作日送达"
        SAY "- 加急快递：1-2 个工作日送达"
        SAY "- 同城配送：当日达或次日达"
        SAY "- 偏远地区：可能延长 1-2 天"
        ASK $continue "请问还有其他问题吗？输入问题继续咨询，或输入 没有了 结束"
        IF $continue CONTAINS "没有" OR $continue CONTAINS "没了" OR $continue CONTAINS "不用" {
            END "感谢您的咨询，祝您生活愉快！如有问题随时找我。"
        } ELSE {
            SET $topic = $continue
            GOTO ask_topic
        }
    }

    # 物流查询相关
    ELIF $topic CONTAINS "物流" OR $topic CONTAINS "快件" OR $topic CONTAINS "到哪" OR $topic CONTAINS "状态" OR $topic == "2" {
        SAY "【物流查询方式】"
        SAY "1. 在订单详情页可查看实时物流信息"
        SAY "2. 关注公众号接收物流推送通知"
        SAY "3. 如需人工查询，请提供订单号"
        ASK $order_input "请问您需要查询具体订单吗？请输入订单号，或输入 不用 返回"
        IF $order_input CONTAINS "不用" OR $order_input CONTAINS "没有" {
            GOTO ask_topic
        } ELSE {
            SET $order_id = $order_input
            CALL query_order($order_id)
        }
        END "物流查询完成。如有其他问题，请重新发起咨询。"
    }

    # 退款售后相关
    ELIF $topic CONTAINS "退" OR $topic CONTAINS "售后" OR $topic CONTAINS "换货" OR $topic CONTAINS "质量" OR $topic == "3" {
        SAY "【退款售后政策】"
        SAY "- 7天无理由退换：商品未使用、包装完好可退"
        SAY "- 15天质量问题：凭质检报告可退换"
        SAY "- 30天保修服务：部分商品享受免费维修"
        SAY ""
        SAY "【退款流程】"
        SAY "订单详情 -> 申请退款 -> 填写原因 -> 等待审核(1-3天) -> 退款到账"
        ASK $need_refund "请问您需要申请退款吗？是/否"
        IF $need_refund CONTAINS "是" OR $need_refund CONTAINS "要" OR $need_refund CONTAINS "需要" {
            SAY "好的，请您登录账户，在我的订单中找到对应订单，点击申请退款按钮操作。"
            SAY "如遇问题，可拨打客服热线：400-123-4567"
        }
        END "售后咨询完成。祝您购物愉快！"
    }

    # 发票问题
    ELIF $topic CONTAINS "发票" OR $topic CONTAINS "开票" OR $topic == "4" {
        SAY "【发票申请说明】"
        SAY "- 订单完成后 30 天内可申请发票"
        SAY "- 支持电子发票(即时开具)和纸质发票(3-5天邮寄)"
        SAY "- 可开具：增值税普通发票、增值税专用发票"
        SAY ""
        SAY "【申请路径】"
        SAY "订单详情 -> 申请发票 -> 选择类型 -> 填写抬头 -> 提交"
        END "发票问题解答完毕。如需其他帮助请重新咨询。"
    }

    # 支付问题
    ELIF $topic CONTAINS "支付" OR $topic CONTAINS "付款" OR $topic CONTAINS "付不了" OR $topic CONTAINS "扣款" OR $topic == "5" {
        SAY "【支付方式】"
        SAY "- 支付宝、微信支付"
        SAY "- 银行卡(储蓄卡/信用卡)"
        SAY "- 花呗、白条分期"
        SAY ""
        SAY "【常见支付问题】"
        SAY "1. 支付失败：请检查网络，或更换支付方式"
        SAY "2. 重复扣款：系统会自动处理，3-5天内原路退回"
        SAY "3. 优惠未生效：请检查优惠券使用条件"
        END "支付问题解答完毕。如仍有问题请联系客服热线。"
    }

    # 会员权益
    ELIF $topic CONTAINS "会员" OR $topic CONTAINS "VIP" OR $topic CONTAINS "积分" OR $topic == "6" {
        SAY "【会员等级及权益】"
        SAY "- 普通会员：消费 1 元 = 1 积分，可兑换优惠券"
        SAY "- 银卡会员：消费满 2000 元升级，享 98 折"
        SAY "- 金卡会员：消费满 5000 元升级，享 95 折 + 专属客服"
        SAY "- 钻石会员：消费满 10000 元升级，享 9 折 + 优先发货"
        SAY ""
        SAY "积分可在会员中心兑换优惠券、礼品等。"
        END "会员权益介绍完毕。期待您的升级！"
    }

    # 优惠活动
    ELIF $topic CONTAINS "优惠" OR $topic CONTAINS "折扣" OR $topic CONTAINS "促销" OR $topic CONTAINS "活动" OR $topic == "7" {
        SAY "【当前优惠活动】"
        SAY "1. 新用户专享：首单立减 10 元"
        SAY "2. 满减活动：满 200 减 30，满 500 减 80"
        SAY "3. 会员专享：每周三会员日 95 折"
        SAY "4. 限时秒杀：每日 10:00/20:00 整点开抢"
        SAY ""
        SAY "更多优惠请关注 APP 首页活动专区！"
        END "优惠信息介绍完毕。祝您购物愉快！"
    }

    # 默认处理 - 未识别的问题
    ELSE {
        SAY "抱歉，我没有完全理解您的问题。"
        ASK $retry_topic "您可以换个方式描述，或选择以下常见问题：\n  1. 快递时效\n  2. 物流查询\n  3. 退款售后\n  4. 其他问题请输入 转人工"
        IF $retry_topic CONTAINS "转人工" OR $retry_topic CONTAINS "人工" {
            SAY "好的，正在为您转接人工客服，请稍候..."
            SAY "人工客服工作时间：9:00-21:00"
            END "转接中，请等待人工客服接入。"
        } ELSE {
            SET $topic = $retry_topic
            GOTO ask_topic
        }
    }
}
