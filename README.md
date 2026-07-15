# GH-consultant-008 — 印刷包装企业 AI 咨询工具集

> WorkBuddy Skills 集合 — 专为中小印刷包装企业设计的 AI 辅助决策工具。

---

## 已收录 Skills

### 1. 客户价值评估（五维评估法）

基于利润贡献、现金流贡献、营收规模、战略价值、合作成本五个维度，对客户进行加权评分和分层分类。

| 核心能力 | 说明 |
|----------|------|
| 五维加权评分 | 利润30% / 现金流25% / 营收20% / 战略15% / 成本10% |
| 四级客户分类 | 优质(≥4.0) / 潜力(3.0-3.9) / 鸡肋(2.0-2.9) / 劣质(<2.0) |
| 自动评分 | 利润、现金流、营收三个维度根据原始数据自动评分 |
| 报告输出 | 分层总览 + 评分明细 + 管理策略 + 行动清单 |

📁 [customer-value-assessment/](./customer-value-assessment/)

---

### 2. 现金流健康度仪表盘

基于 8 个核心财务指标自动计算、红黄绿三色诊断，生成现金流健康度得分和风险预警报告。

| 核心能力 | 说明 |
|----------|------|
| 8 指标诊断 | 现金储备 / 应收周转 / 逾期占比 / 库存周转 / 负债率 / 现金流比率 / 客户集中度 / 毛利率 |
| 红黄绿仪表盘 | 三档阈值自动判定，可视化健康度得分（满分 24） |
| 风险诊断 | 红灯指标逐项分析 + 改善建议 + 3 个月现金流预测 |
| 改善计划 | 针对黄灯/红灯指标的具体行动措施和优先级 |

📁 [cashflow-dashboard/](./cashflow-dashboard/)

---

## 安装方式

### 安装全部 Skills

```bash
git clone https://github.com/Edmond4498/GH-consultant-008.git /tmp/gh-consultant
cp -r /tmp/gh-consultant/customer-value-assessment ~/.workbuddy/skills/
cp -r /tmp/gh-consultant/cashflow-dashboard ~/.workbuddy/skills/
```

### 只安装某一个

```bash
# 例如只安装客户价值评估
git clone https://github.com/Edmond4498/GH-consultant-008.git /tmp/gh-consultant
cp -r /tmp/gh-consultant/customer-value-assessment ~/.workbuddy/skills/
```

### 更新

```bash
cd /tmp/gh-consultant && git pull
cp -r customer-value-assessment ~/.workbuddy/skills/
cp -r cashflow-dashboard ~/.workbuddy/skills/
```

---

## 使用方式

安装后在 WorkBuddy 中直接对话即可，Skill 会自动触发：

- 「帮我评估一下客户价值」
- 「做一次现金流诊断」
- 「看看我的现金流健康不健康」

也支持直接运行脚本：

```bash
# 客户价值评估
python3 customer-value-assessment/scripts/customer_value_assessment.py input.json --company "企业名称"

# 现金流诊断
python3 cashflow-dashboard/scripts/cashflow_dashboard.py input.json --company "企业名称"
```

---

## License

MIT
