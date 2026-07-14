# 客户价值评估 Skill（五维评估法）

> WorkBuddy Skill — 基于五维评估模型对客户进行系统化评分和分层，输出客户分类结果和差异化管理策略。专为中小印刷包装企业设计。

## 功能简介

基于五个维度对客户进行加权评分：

| 维度 | 权重 | 评估内容 |
|------|------|----------|
| 利润贡献 | 30% | 毛利率水平 |
| 现金流贡献 | 25% | 付款行为 / 逾期天数 |
| 营收规模 | 20% | 年采购额 / 营收占比 |
| 战略价值 | 15% | 行业地位 / 品牌影响力 |
| 合作成本 | 10% | 沟通难度 / 投诉频率 / 变更频率 |

根据加权总分将客户分为四类：

| 分类 | 分数区间 | 建议动作 |
|------|----------|----------|
| 优质客户 | >= 4.0 | 全力保住 |
| 潜力客户 | 3.0 - 3.9 | 重点培养 |
| 鸡肋客户 | 2.0 - 2.9 | 控制投入 |
| 劣质客户 | < 2.0 | 果断放弃 |

## 适用场景

- 中小印刷包装企业的客户分层管理
- 资源配置优化
- 客户差异化管理策略制定
- 客户退出决策

## 安装方式

### 方式一：直接安装到 WorkBuddy

```bash
git clone https://github.com/8nfzk9cxyb-creator/GH-consultant-008.git ~/.workbuddy/skills/customer-value-assessment
```

### 方式二：下载 zip 安装

下载仓库 zip 包，解压到 `~/.workbuddy/skills/customer-value-assessment/` 目录即可。

## 使用方式

### 对话式（推荐）

在 WorkBuddy 中直接说：

```
帮我评估一下客户价值
```

AI 会逐个询问客户信息并生成评估报告。

### 批量评估

```bash
python3 scripts/customer_value_assessment.py input.json --company "企业名称" --output report.md
```

**输入 JSON 格式：**

```json
[
  {
    "customer_name": "客户A",
    "profit_contribution": {"gross_margin": 28},
    "cashflow_contribution": {"overdue_days_avg": 5},
    "revenue_scale": {"annual_purchase": 150, "revenue_share": 7.5},
    "strategic_value": {"industry_position": "区域龙头", "score": 4},
    "cooperation_cost": {"communication_difficulty": "低", "score": 4}
  }
]
```

> 利润、现金流、营收三个维度支持自动评分（根据原始数据），战略价值和合作成本需手动评分。

## 输出内容

1. **客户分层总览** — 四类客户的数量、占比、营收贡献
2. **客户评分明细表** — 各维度得分和加权总分（按分数排序）
3. **差异化管理策略** — 每类客户的具体管理措施
4. **行动清单** — 优质客户保住计划、潜力客户提升计划、劣质客户退出计划

## 文件结构

```
customer-value-assessment/
├── SKILL.md                                # 技能主文件（触发条件、工作流程、使用说明）
├── README.md                               # 本文件
├── scripts/
│   ├── customer_value_assessment.py        # 核心评估脚本（加权评分+分类+报告生成）
│   └── example_input.json                  # 示例输入数据
└── references/
    └── scoring_criteria.md                 # 评分标准与管理策略参考文档
```

## 评分标准

详细评分标准请参考 [references/scoring_criteria.md](references/scoring_criteria.md)。

## 边界与限制

- **主观评分风险**：战略价值、合作成本维度存在主观判断，建议多人评估取平均
- **需定期复评**：客户价值动态变化，建议每季度重新评估一次
- **行业适配**：评分标准针对印刷包装行业，其他行业需调整阈值
- **价值不等于满意度**：高价值客户也可能不满意，需结合满意度调查

## License

MIT
