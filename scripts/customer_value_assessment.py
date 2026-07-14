#!/usr/bin/env python3
"""
客户价值评估系统 - 五维评估法
Customer Value Assessment System (Five-Dimensional Model)

基于五维评估模型对客户进行系统化评分和分层，输出客户分类结果和差异化管理策略。

五维评估模型：
1. 利润贡献 (30%) - 毛利率
2. 现金流贡献 (25%) - 付款行为/逾期天数
3. 营收规模 (20%) - 年采购额/营收占比
4. 战略价值 (15%) - 行业地位/品牌影响力
5. 合作成本 (10%) - 沟通/投诉/变更频率
"""

import json
import sys
import os
from datetime import datetime


# ============================================================
# 评分权重配置
# ============================================================
WEIGHTS = {
    "profit_contribution": 0.30,
    "cashflow_contribution": 0.25,
    "revenue_scale": 0.20,
    "strategic_value": 0.15,
    "cooperation_cost": 0.10,
}

# 分类阈值
TIER_THRESHOLDS = {
    "premium": 4.0,      # 优质客户 >= 4.0
    "potential": 3.0,    # 潜力客户 >= 3.0
    "marginal": 2.0,     # 鸡肋客户 >= 2.0
    # 劣质客户 < 2.0
}

TIER_INFO = {
    "premium": {"label": "优质客户", "icon": "STAR", "action": "全力保住",
                "color": "#FFD700"},
    "potential": {"label": "潜力客户", "icon": "BLUE_CIRCLE", "action": "重点培养",
                  "color": "#4A90D9"},
    "marginal": {"label": "鸡肋客户", "icon": "YELLOW_CIRCLE", "action": "控制投入",
                 "color": "#F0AD4E"},
    "inferior": {"label": "劣质客户", "icon": "RED_CIRCLE", "action": "果断放弃",
                 "color": "#D9534F"},
}


# ============================================================
# 自动评分逻辑
# ============================================================

def auto_score_profit(gross_margin):
    """利润贡献自动评分 (1-5分)"""
    if gross_margin is None:
        return None
    if gross_margin > 30:
        return 5
    elif gross_margin >= 25:
        return 4
    elif gross_margin >= 15:
        return 3
    elif gross_margin >= 10:
        return 2
    else:
        return 1


def auto_score_cashflow(overdue_days_avg):
    """现金流贡献自动评分 (1-5分)"""
    if overdue_days_avg is None:
        return None
    if overdue_days_avg == 0:
        return 5
    elif overdue_days_avg <= 7:
        return 4
    elif overdue_days_avg <= 15:
        return 3
    elif overdue_days_avg <= 30:
        return 2
    else:
        return 1


def auto_score_revenue(revenue_share):
    """营收规模自动评分 (1-5分)"""
    if revenue_share is None:
        return None
    if revenue_share > 15:
        return 5
    elif revenue_share >= 10:
        return 4
    elif revenue_share >= 5:
        return 3
    elif revenue_share >= 2:
        return 2
    else:
        return 1


def resolve_score(dimension_data, auto_score_func=None, auto_value_key=None):
    """
    解析评分：优先使用用户提供的 score，若无则尝试自动计算。
    """
    if not dimension_data:
        return None

    # 优先使用用户提供的 score
    if "score" in dimension_data and dimension_data["score"] is not None:
        return dimension_data["score"]

    # 尝试自动计算
    if auto_score_func and auto_value_key:
        raw_value = dimension_data.get(auto_value_key)
        if raw_value is not None:
            return auto_score_func(raw_value)

    return None


# ============================================================
# 核心评估逻辑
# ============================================================

def calculate_weighted_score(customer):
    """
    计算客户的加权总分。
    每个维度优先使用用户提供的 score，否则尝试自动计算。
    """
    scores = {}

    # 利润贡献
    scores["profit"] = resolve_score(
        customer.get("profit_contribution"),
        auto_score_profit,
        "gross_margin"
    )

    # 现金流贡献
    scores["cashflow"] = resolve_score(
        customer.get("cashflow_contribution"),
        auto_score_cashflow,
        "overdue_days_avg"
    )

    # 营收规模
    scores["revenue"] = resolve_score(
        customer.get("revenue_scale"),
        auto_score_revenue,
        "revenue_share"
    )

    # 战略价值（无自动评分逻辑，需用户提供）
    scores["strategic"] = resolve_score(
        customer.get("strategic_value")
    )

    # 合作成本（无自动评分逻辑，需用户提供）
    scores["cost"] = resolve_score(
        customer.get("cooperation_cost")
    )

    # 计算加权总分
    weighted_score = 0.0
    dimension_map = {
        "profit": "profit_contribution",
        "cashflow": "cashflow_contribution",
        "revenue": "revenue_scale",
        "strategic": "strategic_value",
        "cost": "cooperation_cost",
    }

    missing_dims = []
    for dim_key, weight_key in dimension_map.items():
        score = scores[dim_key]
        if score is None:
            missing_dims.append(dim_key)
            continue
        weighted_score += score * WEIGHTS[weight_key]

    # 如果有缺失维度，按可用维度权重重新归一化
    if missing_dims:
        available_weight = sum(
            WEIGHTS[dimension_map[k]] for k in dimension_map if k not in missing_dims
        )
        if available_weight > 0:
            weighted_score = weighted_score / available_weight
        else:
            weighted_score = 0.0

    return round(weighted_score, 2), scores, missing_dims


def classify_customer(score):
    """根据加权总分进行客户分类"""
    if score >= TIER_THRESHOLDS["premium"]:
        return "premium"
    elif score >= TIER_THRESHOLDS["potential"]:
        return "potential"
    elif score >= TIER_THRESHOLDS["marginal"]:
        return "marginal"
    else:
        return "inferior"


def assess_customer(customer):
    """评估单个客户，返回完整评估结果"""
    weighted_score, scores, missing_dims = calculate_weighted_score(customer)
    tier = classify_customer(weighted_score)
    tier_info = TIER_INFO[tier]

    return {
        "customer_name": customer.get("customer_name", "未知客户"),
        "scores": scores,
        "weighted_score": weighted_score,
        "tier": tier,
        "tier_label": tier_info["label"],
        "tier_icon": tier_info["icon"],
        "tier_color": tier_info["color"],
        "recommended_action": tier_info["action"],
        "missing_dims": missing_dims,
        "raw_data": customer,
    }


def assess_customers(customer_list):
    """评估客户列表，返回排序后的评估结果"""
    results = [assess_customer(c) for c in customer_list]
    # 按加权总分降序排列
    results.sort(key=lambda x: x["weighted_score"], reverse=True)
    return results


# ============================================================
# 报告生成
# ============================================================

def generate_summary(results, company_name=""):
    """生成客户分层总览"""
    date_str = datetime.now().strftime("%Y-%m-%d")
    total = len(results)

    tier_counts = {"premium": 0, "potential": 0, "marginal": 0, "inferior": 0}
    tier_revenue = {"premium": 0, "potential": 0, "marginal": 0, "inferior": 0}

    for r in results:
        tier_counts[r["tier"]] += 1
        annual_purchase = r["raw_data"].get("revenue_scale", {}).get("annual_purchase", 0)
        if annual_purchase:
            tier_revenue[r["tier"]] += annual_purchase

    total_revenue = sum(tier_revenue.values()) or 1

    lines = []
    lines.append("=" * 60)
    title = f"客户价值评估报告"
    if company_name:
        title += f" - {company_name}"
    lines.append(title)
    lines.append(f"评估日期：{date_str}")
    lines.append("=" * 60)
    lines.append("")

    for tier_key in ["premium", "potential", "marginal", "inferior"]:
        info = TIER_INFO[tier_key]
        count = tier_counts[tier_key]
        pct = count / total * 100 if total > 0 else 0
        rev_pct = tier_revenue[tier_key] / total_revenue * 100 if total_revenue > 0 else 0
        icon_map = {"STAR": "*", "BLUE_CIRCLE": "O", "YELLOW_CIRCLE": "o", "RED_CIRCLE": "X"}
        icon = icon_map.get(info["icon"], "?")
        lines.append(
            f"  [{icon}] {info['label']}（{r'{:.1f}'.format(_tier_lower(tier_key))}分+）："
            f"{count}家，占比{pct:.1f}%，贡献营收{rev_pct:.1f}%"
        )

    lines.append("")
    lines.append("=" * 60)
    return "\n".join(lines)


def _tier_lower(tier_key):
    """返回该分类的分数下限"""
    return TIER_THRESHOLDS.get(tier_key, 0)


def generate_detail_table(results):
    """生成客户评分明细表"""
    lines = []
    header = (
        f"| 排名 | 客户名称 | 利润(分) | 现金流(分) | 营收(分) | "
        f"战略(分) | 成本(分) | 加权总分 | 分类 | 建议动作 |"
    )
    sep = "|------|----------|---------|-----------|---------|---------|---------|----------|------|----------|"
    lines.append(header)
    lines.append(sep)

    for i, r in enumerate(results, 1):
        s = r["scores"]
        tier_icon_map = {
            "premium": "优质",
            "potential": "潜力",
            "marginal": "鸡肋",
            "inferior": "劣质",
        }
        lines.append(
            f"| {i} | {r['customer_name']} | {s['profit'] or '-'} | "
            f"{s['cashflow'] or '-'} | {s['revenue'] or '-'} | "
            f"{s['strategic'] or '-'} | {s['cost'] or '-'} | "
            f"{r['weighted_score']} | {tier_icon_map[r['tier']]} | "
            f"{r['recommended_action']} |"
        )

    return "\n".join(lines)


def generate_strategy_report(results):
    """生成差异化管理策略"""
    tier_groups = {"premium": [], "potential": [], "marginal": [], "inferior": []}
    for r in results:
        tier_groups[r["tier"]].append(r["customer_name"])

    lines = []

    strategies = {
        "premium": {
            "title": "优质客户管理策略",
            "items": [
                ("服务级别", "高管级对接，每月>=1次拜访"),
                ("排产优先级", "最优先，专属产能预留"),
                ("价格策略", "稳定价格，不主动降价，绝不因竞对降价而流失"),
                ("增值服务", "主动提供行业洞察、设计建议"),
                ("风险防控", "建立流失预警机制，48小时响应"),
            ],
        },
        "potential": {
            "title": "潜力客户管理策略",
            "items": [
                ("服务级别", "专人对接，每2周1次沟通"),
                ("账期优化", "逐步缩短账期，培养付款习惯"),
                ("增量挖掘", "交叉销售，提升钱包份额"),
                ("目标", "6-12个月内转化为优质客户"),
            ],
        },
        "marginal": {
            "title": "鸡肋客户管理策略",
            "items": [
                ("服务级别", "标准化服务，不投入额外资源"),
                ("成本控制", "严格控制服务成本"),
                ("价格策略", "不主动降价，到期自然续约"),
                ("目标", "维持现状，不主动扩张"),
            ],
        },
        "inferior": {
            "title": "劣质客户管理策略",
            "items": [
                ("退出方式", "涨价逼退（涨15-20%）或主动终止"),
                ("时间窗口", "3个月内完成退出"),
                ("应收清理", "退出前必须结清所有应收"),
                ("产能释放", "释放的产能转向优质/潜力客户"),
            ],
        },
    }

    for tier_key in ["premium", "potential", "marginal", "inferior"]:
        customers = tier_groups[tier_key]
        if not customers:
            continue
        strat = strategies[tier_key]
        lines.append(f"### {strat['title']}")
        lines.append(f"涉及客户：{', '.join(customers)}")
        lines.append("")
        lines.append("| 策略项 | 具体措施 |")
        lines.append("|--------|----------|")
        for item, desc in strat["items"]:
            lines.append(f"| {item} | {desc} |")
        lines.append("")

    return "\n".join(lines)


def generate_action_plan(results):
    """生成行动清单"""
    tier_groups = {"premium": [], "potential": [], "marginal": [], "inferior": []}
    for r in results:
        tier_groups[r["tier"]].append(r)

    lines = []
    lines.append("## 客户管理行动计划")
    lines.append("")

    # 优质客户保住计划
    premium = tier_groups["premium"]
    if premium:
        lines.append("### 一、优质客户保住计划")
        lines.append("| 客户 | 加权分 | 风险点 | 保护措施 | 建议完成时间 |")
        lines.append("|------|--------|--------|----------|-------------|")
        for r in premium:
            lines.append(
                f"| {r['customer_name']} | {r['weighted_score']} | "
                f"竞对挖角/需求变化 | 高管拜访+专属产能预留 | 本月底前 |"
            )
        lines.append("")

    # 潜力客户提升计划
    potential = tier_groups["potential"]
    if potential:
        lines.append("### 二、潜力客户提升计划")
        lines.append("| 客户 | 加权分 | 提升方向 | 具体行动 | 目标 |")
        lines.append("|------|--------|----------|----------|------|")
        for r in potential:
            lines.append(
                f"| {r['customer_name']} | {r['weighted_score']} | "
                f"提升账期+增量挖掘 | 专人对接沟通缩短账期，交叉销售 | "
                f"6-12个月转优质 |"
            )
        lines.append("")

    # 劣质客户退出计划
    inferior = tier_groups["inferior"]
    if inferior:
        lines.append("### 三、劣质客户退出计划")
        lines.append("| 客户 | 加权分 | 退出方式 | 时间表 | 应收清理 |")
        lines.append("|------|--------|----------|--------|----------|")
        for r in inferior:
            lines.append(
                f"| {r['customer_name']} | {r['weighted_score']} | "
                f"涨价15-20%逼退 | 3个月内 | 先清应收再退出 |"
            )
        lines.append("")

    return "\n".join(lines)


def generate_full_report(customer_list, company_name=""):
    """生成完整的评估报告"""
    results = assess_customers(customer_list)

    report_parts = []
    report_parts.append(generate_summary(results, company_name))
    report_parts.append("\n## 客户评分明细表\n")
    report_parts.append(generate_detail_table(results))
    report_parts.append("\n## 差异化管理策略\n")
    report_parts.append(generate_strategy_report(results))
    report_parts.append("\n")
    report_parts.append(generate_action_plan(results))

    full_report = "\n".join(report_parts)

    # 同时输出 JSON 格式的结构化结果
    json_output = {
        "company_name": company_name,
        "assessment_date": datetime.now().strftime("%Y-%m-%d"),
        "total_customers": len(results),
        "tier_summary": {},
        "customers": [],
    }

    for tier_key in ["premium", "potential", "marginal", "inferior"]:
        tier_list = [r for r in results if r["tier"] == tier_key]
        json_output["tier_summary"][tier_key] = {
            "label": TIER_INFO[tier_key]["label"],
            "count": len(tier_list),
            "percentage": round(len(tier_list) / len(results) * 100, 1) if results else 0,
        }

    for r in results:
        json_output["customers"].append({
            "customer_name": r["customer_name"],
            "scores": r["scores"],
            "weighted_score": r["weighted_score"],
            "tier": r["tier"],
            "tier_label": r["tier_label"],
            "recommended_action": r["recommended_action"],
            "missing_dims": r["missing_dims"],
        })

    return full_report, json_output, results


# ============================================================
# 命令行入口
# ============================================================

def main():
    """
    用法:
      python customer_value_assessment.py input.json [--company "企业名称"] [--output report.md] [--json output.json]

    input.json 格式:
      [
        {
          "customer_name": "客户A",
          "profit_contribution": {"gross_margin": 28, "score": 4},
          "cashflow_contribution": {"overdue_days_avg": 5, "score": 4},
          "revenue_scale": {"annual_purchase": 200, "revenue_share": 10, "score": 4},
          "strategic_value": {"industry_position": "区域龙头", "score": 4},
          "cooperation_cost": {"communication_difficulty": "低", "score": 4}
        },
        ...
      ]
    """
    if len(sys.argv) < 2:
        print("用法: python customer_value_assessment.py input.json [--company NAME] [--output report.md] [--json output.json]")
        sys.exit(1)

    input_file = sys.argv[1]
    company_name = ""
    output_file = None
    json_output_file = None

    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == "--company" and i + 1 < len(sys.argv):
            company_name = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == "--output" and i + 1 < len(sys.argv):
            output_file = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == "--json" and i + 1 < len(sys.argv):
            json_output_file = sys.argv[i + 1]
            i += 2
        else:
            i += 1

    # 读取客户数据
    with open(input_file, "r", encoding="utf-8") as f:
        customer_list = json.load(f)

    # 生成报告
    report, json_data, results = generate_full_report(customer_list, company_name)

    # 输出到文件或控制台
    if output_file:
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"报告已生成: {output_file}")
    else:
        print(report)

    if json_output_file:
        with open(json_output_file, "w", encoding="utf-8") as f:
            json.dump(json_data, f, ensure_ascii=False, indent=2)
        print(f"JSON数据已生成: {json_output_file}")


if __name__ == "__main__":
    main()
