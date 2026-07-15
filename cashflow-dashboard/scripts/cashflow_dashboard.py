#!/usr/bin/env python3
"""
现金流健康度仪表盘 — 核心计算与报告生成引擎
基于8个核心指标自动评分，生成仪表盘、风险诊断报告和月度分析表
"""

import json
import sys
from datetime import datetime
from typing import Any, Optional

# ============================================================
# 指标阈值定义（印刷包装行业标准）
# ============================================================
THRESHOLDS = {
    "cash_months": {
        "name": "现金储备",
        "unit": "个月",
        "red": 1.0,      # <1 危险
        "yellow": 2.0,   # 1-2 警戒
        "green_min": 3.0,  # >=3 健康
        "direction": "higher_better",
        "description": "当前现金能支撑运营的月数，反映短期生存能力",
    },
    "ar_turnover": {
        "name": "应收周转天数",
        "unit": "天",
        "red": 90,       # >90 危险
        "yellow": 60,    # 60-90 警戒
        "green_max": 45, # <45 健康
        "direction": "lower_better",
        "description": "应收账款平均回款天数，反映资金回笼效率",
    },
    "overdue_ratio": {
        "name": "逾期应收占比",
        "unit": "%",
        "red": 30,       # >30% 危险
        "yellow": 10,    # 10-30% 警戒
        "green_max": 10, # <10% 健康
        "direction": "lower_better",
        "description": "逾期应收账款占总应收的比例，反映客户信用质量和催收效果",
    },
    "inventory_turnover": {
        "name": "库存周转天数",
        "unit": "天",
        "red": 60,       # >60 危险
        "yellow": 45,    # 45-60 警戒
        "green_max": 30, # <30 健康
        "direction": "lower_better",
        "description": "库存物料平均持有天数，反映库存管理效率",
    },
    "debt_ratio": {
        "name": "负债率",
        "unit": "%",
        "red": 70,       # >70% 危险
        "yellow": 50,    # 50-70% 警戒
        "green_max": 50, # <50% 健康
        "direction": "lower_better",
        "description": "总负债占总资产的比例，反映财务杠杆和偿债风险",
    },
    "cashflow_ratio": {
        "name": "经营现金流比率",
        "unit": "倍",
        "red": 0.5,      # <0.5 危险
        "yellow": 1.0,   # 0.5-1.0 警戒
        "green_min": 1.0, # >=1.0 健康
        "direction": "higher_better",
        "description": "经营现金流净额与净利润的比率，反映利润含金量",
    },
    "customer_concentration": {
        "name": "客户集中度",
        "unit": "%",
        "red": 40,       # >40% 危险
        "yellow": 20,    # 20-40% 警戒
        "green_max": 20, # <20% 健康
        "direction": "lower_better",
        "description": "最大客户采购额占比，反映客户依赖风险",
    },
    "gross_margin": {
        "name": "综合毛利率",
        "unit": "%",
        "red": 10,       # <10% 危险
        "yellow": 18,    # 10-18% 警戒
        "green_min": 18, # >=18% 健康
        "direction": "higher_better",
        "description": "综合毛利占营收的比例，反映产品附加值和定价能力",
    },
}

# ============================================================
# 改善建议库
# ============================================================
IMPROVEMENT_ADVICE = {
    "cash_months": {
        "red": [
            "紧急预警：现金储备严重不足，随时可能断裂",
            "立即暂停所有非必要性支出",
            "加速催收应收账款，争取两周内回笼资金",
            "与银行协商短期贷款或授信额度",
            "考虑处置闲置资产变现",
        ],
        "yellow": [
            "现金储备处于警戒水平，需加强现金流管理",
            "制定未来3个月现金流滚动预测",
            "控制原材料采购节奏，减少预付款",
            "争取供应商延长账期",
        ],
        "green": [],
    },
    "ar_turnover": {
        "red": [
            "应收周转天数严重超标，大量资金被客户占用",
            "立即成立催收专项小组，按逾期金额排序逐家催收",
            "逾期超60天客户暂停发货",
            "清理长期挂账的呆坏账",
            "新客户一律实行预付款或货到付款",
        ],
        "yellow": [
            "应收周转偏慢，需加强账款管理",
            "对老客户评估信用等级，分级设定账期",
            "建立逾期预警机制，到期前3天自动提醒",
            "对提前付款客户给予折扣激励",
        ],
        "green": [],
    },
    "overdue_ratio": {
        "red": [
            "逾期占比过高，信用风险管理严重失控",
            "暂停所有逾期客户的新订单",
            "委托第三方催收机构处理大额逾期",
            "建立客户黑名单制度，逾期3次以上永久列入",
        ],
        "yellow": [
            "逾期占比偏高，需加大催收力度",
            "逾期超15天客户暂停发货",
            "定期发送账单提醒和对账函",
            "将逾期率纳入销售团队KPI考核",
        ],
        "green": [],
    },
    "inventory_turnover": {
        "red": [
            "库存积压严重，大量资金沉淀在仓库",
            "本周内完成全盘库存盘点",
            "超60天未动销成品立即折价处置",
            "超90天原材料评估报废或转售",
            "建立安全库存预警机制，严格按JIT补货",
        ],
        "yellow": [
            "库存周转偏慢，存在积压风险",
            "盘点超45天未动销物料清单",
            "优化采购计划，减少单次采购批量",
            "与供应商协商寄售或VMI模式",
        ],
        "green": [],
    },
    "debt_ratio": {
        "red": [
            "负债率过高，偿债风险极大",
            "立即停止新增借贷行为",
            "制定3年降杠杆计划，每年降低负债率不少于5个百分点",
            "优先偿还高息贷款",
            "探索股权融资替代债权融资",
        ],
        "yellow": [
            "负债率偏高，需控制债务规模",
            "暂缓新增固定资产投资",
            "将每年利润的30%用于偿还债务",
            "优化债务结构，用长债置换短债",
        ],
        "green": [],
    },
    "cashflow_ratio": {
        "red": [
            "经营现金流远低于净利润，利润含金量极低",
            "排查利润是否主要来自应收账款虚增",
            "严格按收付实现制评估业务质量",
            "降低赊销比例，提升现款交易占比",
        ],
        "yellow": [
            "经营现金流低于净利润，利润质量有待提升",
            "分析现金流与利润的差距原因",
            "控制应收账款增长速度",
            "优化营运资金管理",
        ],
        "green": [],
    },
    "customer_concentration": {
        "red": [
            "客户集中度风险极高，大客户一旦流失则企业面临生存危机",
            "立即启动客户多元化战略",
            "分析Top3客户流失概率，制定应急预案",
            "主动拓展新行业新客户，降低单一客户依赖",
            "评估是否可为核心客户提供差异化服务增加粘性",
        ],
        "yellow": [
            "客户集中度偏高，需关注多元化发展",
            "制定新客户开发计划，明确每月新增目标",
            "维护好现有中小客户关系，防止边缘化流失",
            "评估现有客户交叉销售和升级空间",
        ],
        "green": [],
    },
    "gross_margin": {
        "red": [
            "毛利率过低，产品附加值严重不足",
            "立即审查产品定价策略，对低毛利产品提价或淘汰",
            "分析成本结构，是否有不合理的成本项",
            "减少低端产品比重，聚焦高附加值品类",
            "评估是否出现恶性价格战，必要时主动退出",
        ],
        "yellow": [
            "毛利率偏低，需提升产品附加值",
            "对每个产品线进行毛利分析，淘汰亏损产品",
            "通过工艺改进和材料优化降低成本",
            "增加设计服务和增值服务收入占比",
            "优化客户结构，减少低价竞争客户",
        ],
        "green": [],
    },
}


def get_status(indicator_key: str, value: float) -> tuple[str, str]:
    """
    根据阈值判定指标状态
    返回: (status_code, status_label)
    status_code: 'red' | 'yellow' | 'green'
    status_label: '🔴危险' | '🟡警戒' | '🟢健康'
    """
    t = THRESHOLDS[indicator_key]
    direction = t["direction"]

    if direction == "lower_better":
        if "green_max" in t and value < t["green_max"]:
            return ("green", "🟢健康")
        if "red" in t and value >= t["red"]:
            return ("red", "🔴危险")
        return ("yellow", "🟡警戒")
    else:  # higher_better
        if "green_min" in t and value >= t["green_min"]:
            return ("green", "🟢健康")
        if "red" in t and value < t["red"]:
            return ("red", "🔴危险")
        return ("yellow", "🟡警戒")


def get_threshold_range(indicator_key: str) -> str:
    """获取指标阈值范围的文字描述"""
    t = THRESHOLDS[indicator_key]
    direction = t["direction"]
    if direction == "lower_better":
        g = t.get("green_max")
        y = t.get("yellow")
        r = t.get("red")
        return f"<{g}" if g else f"<{y}"
    else:
        g = t.get("green_min")
        y = t.get("yellow")
        r = t.get("red")
        return f">={g}" if g else f">={y}"


def calculate_indicators(data: dict) -> list[dict]:
    """根据输入数据计算所有8个指标"""
    indicators = []

    # 1. 现金储备（月）
    val = round(data["cash_balance"] / data["monthly_expense"], 1)
    status, label = get_status("cash_months", val)
    indicators.append({
        "key": "cash_months",
        "name": "现金储备",
        "emoji": "💰",
        "value": val,
        "unit": "个月",
        "formula": "现金余额 ÷ 月均支出",
        "status": status,
        "label": label,
        "description": THRESHOLDS["cash_months"]["description"],
    })

    # 2. 应收周转天数
    val = round((data["accounts_receivable"] / data["annual_revenue"]) * 365, 1)
    status, label = get_status("ar_turnover", val)
    indicators.append({
        "key": "ar_turnover",
        "name": "应收周转",
        "emoji": "📋",
        "value": val,
        "unit": "天",
        "formula": "(应收 ÷ 年营收) × 365",
        "status": status,
        "label": label,
        "description": THRESHOLDS["ar_turnover"]["description"],
    })

    # 3. 逾期应收占比
    val = round((data["overdue_receivable"] / data["accounts_receivable"]) * 100, 1)
    status, label = get_status("overdue_ratio", val)
    indicators.append({
        "key": "overdue_ratio",
        "name": "逾期占比",
        "emoji": "⚠️",
        "value": val,
        "unit": "%",
        "formula": "逾期应收 ÷ 应收总额",
        "status": status,
        "label": label,
        "description": THRESHOLDS["overdue_ratio"]["description"],
    })

    # 4. 库存周转天数
    val = round((data["inventory_value"] / data["monthly_consumption"]) * 30, 1)
    status, label = get_status("inventory_turnover", val)
    indicators.append({
        "key": "inventory_turnover",
        "name": "库存周转",
        "emoji": "📦",
        "value": val,
        "unit": "天",
        "formula": "库存金额 ÷ 月均消耗",
        "status": status,
        "label": label,
        "description": THRESHOLDS["inventory_turnover"]["description"],
    })

    # 5. 负债率
    val = round((data["total_liabilities"] / data["total_assets"]) * 100, 1)
    status, label = get_status("debt_ratio", val)
    indicators.append({
        "key": "debt_ratio",
        "name": "负债率",
        "emoji": "💳",
        "value": val,
        "unit": "%",
        "formula": "负债 ÷ 资产",
        "status": status,
        "label": label,
        "description": THRESHOLDS["debt_ratio"]["description"],
    })

    # 6. 经营现金流比率
    val = round(data["operating_cashflow"] / data["net_profit"], 2)
    status, label = get_status("cashflow_ratio", val)
    indicators.append({
        "key": "cashflow_ratio",
        "name": "现金流比率",
        "emoji": "💵",
        "value": val,
        "unit": "倍",
        "formula": "经营现金流 ÷ 净利润",
        "status": status,
        "label": label,
        "description": THRESHOLDS["cashflow_ratio"]["description"],
    })

    # 7. 客户集中度
    val = round((data["top1_customer_revenue"] / data["annual_revenue"]) * 100, 1)
    status, label = get_status("customer_concentration", val)
    indicators.append({
        "key": "customer_concentration",
        "name": "客户集中度",
        "emoji": "🎯",
        "value": val,
        "unit": "%",
        "formula": "Top1 ÷ 总营收",
        "status": status,
        "label": label,
        "description": THRESHOLDS["customer_concentration"]["description"],
    })

    # 8. 综合毛利率（直接传入）
    val = float(data["gross_margin"])
    status, label = get_status("gross_margin", val)
    indicators.append({
        "key": "gross_margin",
        "name": "综合毛利率",
        "emoji": "📊",
        "value": val,
        "unit": "%",
        "formula": "直接输入",
        "status": status,
        "label": label,
        "description": THRESHOLDS["gross_margin"]["description"],
    })

    return indicators


def calculate_trends(indicators: list[dict], last_month_data: Optional[dict]) -> list[dict]:
    """计算环比趋势，将上月数据注入指标"""
    if not last_month_data:
        return indicators

    last_indicators = calculate_indicators(last_month_data)
    last_map = {ind["key"]: ind for ind in last_indicators}

    for ind in indicators:
        key = ind["key"]
        if key in last_map:
            last_val = last_map[key]["value"]
            diff = round(ind["value"] - last_val, 1)
            if diff > 0.01:
                ind["trend"] = f"↑ +{diff}"
                ind["trend_direction"] = "up" if THRESHOLDS[key]["direction"] == "higher_better" else "down"
            elif diff < -0.01:
                ind["trend"] = f"↓ {diff}"
                ind["trend_direction"] = "down" if THRESHOLDS[key]["direction"] == "higher_better" else "up"
            else:
                ind["trend"] = "→ 持平"
                ind["trend_direction"] = "flat"
            ind["last_value"] = last_val
        else:
            ind["trend"] = "-"

    return indicators


def generate_dashboard(indicators: list[dict], company_name: str, report_month: str) -> str:
    """生成ASCII仪表盘"""
    lines = []
    lines.append("╔══════════════════════════════════════════════════════════════╗")
    lines.append(f"║         现金流健康度仪表盘 - {company_name}              ║")
    lines.append(f"║               {report_month}                                     ║")
    lines.append("╠══════════════════════════════════════════════════════════════╣")
    lines.append("║                                                            ║")

    for ind in indicators:
        name = ind["emoji"] + " " + ind["name"]
        value_str = f"{ind['value']}{ind['unit']}"
        status_str = ind["label"]

        trend_str = ind.get("trend", "")
        if "last_value" in ind:
            trend_str = f"上月: {ind['last_value']}{ind['unit']}  {ind.get('trend', '')}"

        # 格式对齐
        line = f"║  {name:<12} │ {value_str:<8} │ {status_str:<8} │ {trend_str:<22} ║"
        lines.append(line)

    lines.append("║                                                            ║")
    lines.append("╠══════════════════════════════════════════════════════════════╣")

    # 综合评分
    reds = [i for i in indicators if i["status"] == "red"]
    yellows = [i for i in indicators if i["status"] == "yellow"]
    greens = [i for i in indicators if i["status"] == "green"]
    summary = f"综合评分：{len(reds)}项红灯 / {len(yellows)}项黄灯 / {len(greens)}项绿灯"
    score = len(greens) * 3 + len(yellows) * 1.5 - len(reds) * 2
    lines.append(f"║  {summary:<52} ║")
    lines.append(f"║  健康指数：{score:.1f}/24（{len(greens)}绿×3 + {len(yellows)}黄×1.5 - {len(reds)}红×2）         ║")
    lines.append("╚══════════════════════════════════════════════════════════════╝")

    return "\n".join(lines)


def generate_detail_table(indicators: list[dict]) -> str:
    """生成指标明细表（Markdown格式）"""
    lines = []
    lines.append("## 指标明细表\n")
    lines.append("| 指标 | 计算公式 | 当前值 | 🔴危险 | 🟡警戒 | 🟢健康 | 状态 | 趋势 |")
    lines.append("|------|----------|--------|--------|--------|--------|------|------|")

    for ind in indicators:
        t = THRESHOLDS[ind["key"]]
        direction = t["direction"]
        if direction == "lower_better":
            red_str = f">{t['red']}{ind['unit']}" if 'red' in t else "-"
            yellow_str = f"{t['yellow']}-{t['red']}{ind['unit']}" if 'yellow' in t else "-"
            green_str = f"<{t['green_max']}{ind['unit']}" if 'green_max' in t else "-"
        else:
            red_str = f"<{t['red']}{ind['unit']}" if 'red' in t else "-"
            yellow_str = f"{t['red']}-{t['yellow']}{ind['unit']}" if 'yellow' in t else "-"
            green_str = f">={t['green_min']}{ind['unit']}" if 'green_min' in t else "-"

        trend = ind.get("trend", "-")
        lines.append(
            f"| {ind['emoji']} {ind['name']} | {ind['formula']} | {ind['value']}{ind['unit']} | "
            f"{red_str} | {yellow_str} | {green_str} | {ind['label']} | {trend} |"
        )

    return "\n".join(lines)


def generate_risk_report(indicators: list[dict], data: dict, company_name: str) -> str:
    """生成风险诊断报告"""
    lines = []
    lines.append(f"## 现金流风险诊断报告 — {company_name}\n")

    reds = [i for i in indicators if i["status"] == "red"]
    yellows = [i for i in indicators if i["status"] == "yellow"]
    greens = [i for i in indicators if i["status"] == "green"]

    # 一、核心发现
    lines.append("### 一、核心发现\n")

    if reds:
        lines.append(f"**🔴 红灯指标：{len(reds)}项（需立即处理）**\n")
        for i, ind in enumerate(reds, 1):
            lines.append(f"**{i}. {ind['emoji']} {ind['name']}：{ind['value']}{ind['unit']}**")
            lines.append(f"> {ind['description']}")
            advice_list = IMPROVEMENT_ADVICE.get(ind["key"], {}).get("red", [])
            for advice in advice_list:
                lines.append(f"- {advice}")
            lines.append("")
    else:
        lines.append("**🎉 无红灯指标，现金流基本安全**\n")

    if yellows:
        lines.append(f"**🟡 黄灯指标：{len(yellows)}项（需关注改善）**\n")
        for i, ind in enumerate(yellows, 1):
            lines.append(f"**{i}. {ind['emoji']} {ind['name']}：{ind['value']}{ind['unit']}**")
            lines.append(f"> {ind['description']}")
            advice_list = IMPROVEMENT_ADVICE.get(ind["key"], {}).get("yellow", [])
            for advice in advice_list:
                lines.append(f"- {advice}")
            lines.append("")

    if greens:
        lines.append(f"**🟢 绿灯指标：{len(greens)}项（保持优势）**\n")
        for ind in greens:
            lines.append(f"- {ind['emoji']} {ind['name']}：{ind['value']}{ind['unit']} ✅ 健康")
        lines.append("")

    # 二、改善优先级
    lines.append("### 二、改善优先级\n")
    lines.append("| 优先级 | 改善项 | 预期效果 | 行动计划 |")
    lines.append("|--------|--------|----------|----------|")

    priority_items = []
    for ind in reds:
        key = ind["key"]
        if key == "cash_months":
            priority_items.append((f"补充现金储备", "保障3个月运营安全", "加速催收+暂停非必要支出+申请短期贷款"))
        elif key == "ar_turnover":
            priority_items.append((f"加速应收周转", "预计回笼资金{data.get('accounts_receivable', 0) * 0.3:.0f}万", "成立催收小组+逾60天停发货+客户分级"))
        elif key == "overdue_ratio":
            priority_items.append((f"降低逾期占比", "回收逾期款{data.get('overdue_receivable', 0)}万", "暂停逾期客户发货+第三方催收"))
        elif key == "inventory_turnover":
            stuck = data.get("inventory_value", 0) * 0.33
            priority_items.append((f"清理积压库存", f"释放现金约{stuck:.0f}万", "全盘盘点+超60天处置+建立JIT补货"))
        elif key == "debt_ratio":
            priority_items.append((f"降低负债率", "降低财务风险", "停止借贷+利润还债+优化结构"))
        elif key == "cashflow_ratio":
            priority_items.append((f"提升现金流质量", "提高利润含金量", "减少赊销+控制应收+优化营运资金"))
        elif key == "customer_concentration":
            priority_items.append((f"客户多元化", "降低大客户依赖", "拓展新客户+交叉销售+应急预案"))
        elif key == "gross_margin":
            priority_items.append((f"提升毛利率", "增加利润空间", "调价+淘汰低毛利产品+降本"))

    for i, (item, effect, action) in enumerate(priority_items):
        p = f"P{i//2}"
        lines.append(f"| {p} | {item} | {effect} | {action} |")

    lines.append("")

    # 三、现金流预测
    lines.append("### 三、现金流预测（未来3个月）\n")
    cash = data["cash_balance"]
    monthly_out = data["monthly_expense"]

    # 乐观：收款加速+成本控制，每月缺口减少20%
    opt_end = cash
    for _ in range(3):
        net = (data.get("operating_cashflow", 0) / 3) * 1.2
        opt_end += net
    lines.append(f"- **乐观情景**（催收见效+订单增长）：期末现金余额约 **{opt_end:.0f}万元**")

    # 基准：按当前趋势
    base_end = cash
    for _ in range(3):
        net = (data.get("operating_cashflow", 0) / 3)
        base_end += net
    lines.append(f"- **基准情景**（维持现状）：期末现金余额约 **{base_end:.0f}万元**")

    # 悲观：回款恶化+成本上升
    pess_end = cash
    for _ in range(3):
        net = (data.get("operating_cashflow", 0) / 3) * 0.7
        pess_end += net
    lines.append(f"- **悲观情景**（回款恶化+成本上升）：期末现金余额约 **{pess_end:.0f}万元**")

    lines.append(f"\n> 当前现金可维持运营：**{cash / monthly_out:.1f}个月**")
    if cash / monthly_out < 1:
        lines.append("> ⚠️ **紧急预警：现金不足以支撑1个月运营，必须立即采取行动！**")

    lines.append("")

    # 四、月度现金流分析表模板
    lines.append("### 四、月度现金流分析表\n")
    lines.append("```")
    lines.append("月份：_______________")
    lines.append("")
    lines.append("一、现金流入")
    lines.append("  销售回款：_______________")
    lines.append("  其他收入：_______________")
    lines.append(f"  合计流入：_______________（参考：月均 {data.get('annual_revenue', 0) / 12:.0f}万）")
    lines.append("")
    lines.append("二、现金流出")
    lines.append("  原材料采购：_______________")
    lines.append("  人工成本：_______________")
    lines.append("  设备/固定资产：_______________")
    lines.append("  管理费用：_______________")
    lines.append("  税费：_______________")
    lines.append("  还贷付息：_______________")
    lines.append(f"  合计流出：_______________（参考：月均 {data.get('monthly_expense', 0)}万）")
    lines.append("")
    lines.append("三、净现金流 = 流入 - 流出：_______________")
    lines.append("")
    lines.append(f"四、期末现金余额：_______________（期初：{data['cash_balance']}万）")
    lines.append(f"  可维持运营月数：_______________（当前：{data['cash_balance'] / data['monthly_expense']:.1f}个月）")
    lines.append("```")

    return "\n".join(lines)


def generate_full_report(data: dict, company_name: str = "本企业",
                         report_month: Optional[str] = None,
                         last_month_data: Optional[dict] = None) -> dict:
    """
    主入口：生成完整报告
    返回: {
        "report_markdown": str,       # 完整Markdown报告
        "dashboard_text": str,         # ASCII仪表盘
        "indicators": list[dict],      # 指标明细
        "summary": dict                # 汇总统计
    }
    """
    if report_month is None:
        report_month = datetime.now().strftime("%Y年%m月")

    # 计算指标
    indicators = calculate_indicators(data)

    # 如果有上月数据，计算趋势
    if last_month_data:
        indicators = calculate_trends(indicators, last_month_data)

    # 生成各部分
    dashboard = generate_dashboard(indicators, company_name, report_month)
    detail_table = generate_detail_table(indicators)
    risk_report = generate_risk_report(indicators, data, company_name)

    # 组装完整报告
    report = f"# 现金流健康度诊断报告\n\n"
    report += f"**企业：** {company_name} | **报告月份：** {report_month} | **生成时间：** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
    report += "---\n\n"
    report += "## 一、健康度仪表盘\n\n"
    report += "```\n" + dashboard + "\n```\n\n"
    report += "---\n\n"
    report += detail_table + "\n\n"
    report += "---\n\n"
    report += risk_report

    # 汇总统计
    reds = [i for i in indicators if i["status"] == "red"]
    yellows = [i for i in indicators if i["status"] == "yellow"]
    greens = [i for i in indicators if i["status"] == "green"]

    summary = {
        "total_indicators": 8,
        "red_count": len(reds),
        "yellow_count": len(yellows),
        "green_count": len(greens),
        "health_score": len(greens) * 3 + len(yellows) * 1.5 - len(reds) * 2,
        "red_items": [i["name"] for i in reds],
        "yellow_items": [i["name"] for i in yellows],
        "green_items": [i["name"] for i in greens],
    }

    return {
        "report_markdown": report,
        "dashboard_text": dashboard,
        "indicators": indicators,
        "summary": summary,
    }


# ============================================================
# CLI入口
# ============================================================
def main():
    import argparse

    parser = argparse.ArgumentParser(description="现金流健康度仪表盘 - 生成诊断报告")
    parser.add_argument("input", help="输入JSON文件路径")
    parser.add_argument("--company", "-c", default="本企业", help="企业名称")
    parser.add_argument("--month", "-m", default=None, help="报告月份（如2026年7月）")
    parser.add_argument("--output", "-o", default=None, help="输出Markdown文件路径")
    parser.add_argument("--json", "-j", default=None, help="输出JSON数据文件路径")
    parser.add_argument("--last-month", "-l", default=None, help="上月数据JSON文件路径（用于趋势对比）")

    args = parser.parse_args()

    # 读取输入
    with open(args.input, "r", encoding="utf-8") as f:
        data = json.load(f)

    # 支持两种格式：直接对象 或 { "data": {...}, "last_month_data": {...}, "company_name": "..." }
    if isinstance(data, dict) and "cash_balance" not in data:
        meta_data = data
        data = meta_data.get("data", meta_data)
        if "last_month_data" in meta_data and not args.last_month:
            args.last_month = None  # handled separately
        if "company_name" in meta_data and args.company == "本企业":
            args.company = meta_data["company_name"]

    last_month_data = None
    if args.last_month:
        with open(args.last_month, "r", encoding="utf-8") as f:
            last_month_data = json.load(f)

    # 生成报告
    result = generate_full_report(data, args.company, args.month, last_month_data)

    # 输出
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(result["report_markdown"])
        print(f"✅ 报告已保存至：{args.output}")

    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(result["summary"], f, ensure_ascii=False, indent=2)
        print(f"✅ JSON数据已保存至：{args.json}")

    if not args.output and not args.json:
        print(result["report_markdown"])


if __name__ == "__main__":
    main()
