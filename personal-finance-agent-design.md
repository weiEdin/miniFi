# 个人财务体检系统 — 需求与设计文档 v2

> 本文档遵循"先对齐需求，再动手实现"的原则：先把假设、边界情况、数据模型定死，再进入编码阶段。后续如有新决策，在此文档基础上追加修订，不要另起一份。

## 1. 产品愿景

### 1.1 定位

这不是记账工具，也不是投资工具，而是**个人财务体检系统**。

核心价值：用每周 15 分钟维护成本，换取可信的个人财务全景、健康诊断和改进建议。

### 1.2 核心问题

系统持续回答：
1. 我的财务全景是否可信？
2. 我的财务健康度如何？
3. 哪些地方正在变差？
4. 哪些地方可以改进？
5. 哪些数据需要我补充，才能让判断更可靠？

### 1.3 产品原则

- **先保证账清楚，再保证现金流安全，再评估风险，最后才谈投资机会**
- 报告要带置信度（数据完整度、新鲜度、估算项、不确定项）
- 不追求"每笔消费精确分类"，优先做好"资产、负债、现金流、风险、行动建议"
- 日常提醒只处理高确定性、高行动价值的事
- 所有阈值可调（默认给建议，但用户可修改）

---

## 2. 账户全景

### 2.1 账户列表

| 机构 | 类型 | 币种 | 数据获取方式 | 用途域 |
|---|---|---|---|---|
| IBKR US | 证券账户 | USD | Flex Query API | Investment |
| IBKR UK | 证券账户 | GBP | Flex Query API | Investment |
| 平安证券 | 证券账户 | CNY | 手动导入 | Investment |
| Barclays | 现金账户 | GBP | 手动导出 CSV/PDF | UK Operations |
| Monzo | 现金账户 | GBP | 手动导出 | UK Operations |
| Chase | 现金账户 | GBP | 手动导出 | UK Operations |
| NatWest | 现金账户 | GBP | 手动导出 | UK Operations |
| HSBC | 现金账户 | GBP | 手动导出 | UK Operations |
| First Direct | 现金账户 | GBP | 手动导出 | UK Operations |
| Amex | 信用卡 | GBP | 手动导出 | UK Operations |
| Halifax | 信用卡 | GBP | 手动导出 | UK Operations |
| 招商银行 | 现金账户 | CNY | 手动导出 | China Living |
| 支付宝 | 现金账户 | CNY | 手动导出 | China Living |

### 2.2 账户角色

每个账户在系统里不只是银行名，而是有明确角色：

| 账户 | 角色 | 说明 |
|---|---|---|
| Barclays | PAYMENT_HUB | 英国主要支出和还款出口 |
| Chase | LIQUIDITY_BUFFER | 英国活期/现金池，给Barclays补水 |
| Amex | CREDIT_CARD | 信用卡，有账单日和还款日 |
| 招商银行 | LIVING_RESERVE | 中国生活安全垫 |
| 支付宝 | LIVING_EXPENSE | 中国日常支出 |
| IBKR US | INVESTMENT_US | 美股/美元投资 |
| IBKR UK | INVESTMENT_UK | 英股/英镑/全球ETF投资 |
| 平安证券 | INVESTMENT_CN | A股/人民币投资 |

---

## 3. 用途域（Money Domain）

### 3.1 五个用途域

| Domain | 说明 | 核心问题 |
|---|---|---|
| China Living | 人民币生活安全垫 | RMB可用现金是否覆盖6个月中国生活开支？ |
| UK Operations | Barclays/Chase/英国房产/GBP收支 | 英国房产现金流是否自洽？Barclays是否总是有钱？ |
| Investment_CN | 中国投资资产 | 配置是否合理？集中度是否过高？ |
| Investment_UK | 英国投资资产 | 同上 |
| Investment_US | 美国投资资产 | 同上 |
| Tax Reserve | 税务准备和报税记录 | 本年度税务事件是否已归档？ |
| Long-term / Illiquid | 房产、长期锁定资产 | 流动性如何？是否影响短期现金流？ |

### 3.2 用途域 vs 市场暴露

系统同时支持两套标签：

**用途域**（产品决策用）：
- China Living
- UK Operations
- Investment (CN/UK/US)
- Tax Reserve
- Long-term Assets

**市场/风险暴露**（风险分析用）：
- 市场：China / UK / US
- 币种：CNY / GBP / USD
- 资产类别：cash / stock / ETF / fixed deposit / property
- 流动性：T+0 / 7 days / 30 days / locked / illiquid
- 税务区域：UK / China / US / unknown

示例：
- IBKR US 股票 → `Investment domain + US market + USD currency`
- 平安证券 → `Investment domain + China market + CNY currency`
- 英国房产 → `UK Operations + UK market + GBP currency`

---

## 4. 两个现金流世界

### 4.1 世界A：英国资产经营系统

- Barclays：英国支出和还款出口
- Chase：英国活期/现金池，给Barclays补水
- 英国房产：投资资产
- 房租：GBP收入
- 英国贷款/信用卡/相关开支：GBP支出
- 英国股票/ETF/定存：资产配置的一部分

核心问题：
- 英国房产现金流是否自洽？
- 房租是否覆盖贷款和相关费用？
- Barclays作为支付出口是否总是有钱？
- Chase是否能及时给Barclays补水？
- 英国资产有没有产生过多GBP风险或流动性错配？

### 4.2 世界B：中国生活安全系统

- 人民币现金：生活安全垫
- 招商银行/支付宝：生活支出与现金管理
- A股/人民币股票：投资资产
- 6个月安全垫：用人民币计算

核心问题：
- RMB可用现金是否覆盖6个月中国生活开支？
- 人民币股票不应该被误算成生活安全垫
- 中国生活资金是否和英国投资/房产资金隔离
- 如果没有固定收入，安全垫是否在被缓慢消耗？

---

## 5. 财务健康度维度

### 5.1 六个仪表

系统不给一个总分，而是分六个维度评估：

| 维度 | 说明 | 状态 |
|---|---|---|
| 全景可信度 | 数据是否完整、新鲜 | 🟢🟡🔴⚪ |
| 流动性健康 | 现金和可快速变现资产够不够 | 🟢🟡🔴⚪ |
| 现金流健康 | 收入、固定支出、信用卡、还贷是否平衡 | 🟢🟡🔴⚪ |
| 负债健康 | 债务水平、利率、还款压力 | 🟢🟡🔴⚪ |
| 集中度风险 | 单一国家、币种、券商、股票、房产暴露 | 🟢🟡🔴⚪ |
| 操作健康 | 账单是否按时、账户是否太分散、是否有遗漏 | 🟢🟡🔴⚪ |

状态含义：
- 🟢 绿色：健康
- 🟡 黄色：可改进
- 🔴 红色：需要处理
- ⚪ 灰色：数据不足

### 5.2 现金安全垫

不只是总现金，而是按币种、可用性和期限拆开：

- GBP 可用现金
- USD 可用现金
- CNY 可用现金
- 可快速变现资产
- 已锁定资金（定存）
- 未来6个月确定支出覆盖率

标准：至少覆盖6个月必要支出 + 所有已知贷款/信用卡到期款项

### 5.3 债务履约安全

- 未来7/14/30/90天有哪些还款
- 对应账户是否有足够现金
- 是否存在币种错配
- 房租晚到账或空置时是否还能覆盖
- 信用卡statement balance和due date是否安全

### 5.4 资产配置合理性

- 现金/定存/股票/ETF/房产比例
- 流动资产 vs 非流动资产
- 风险资产 vs 稳定资产
- 英国/美国/中国暴露
- GBP/USD/CNY暴露
- 单一券商/银行平台集中度

配置合理性和现金安全垫绑定：只有安全垫稳定后，才讨论多余现金怎么配置。

### 5.5 投资集中度

- 单一个股占净资产比例
- 单一ETF/基金占比
- 单一行业/主题暴露
- 单一市场暴露
- 单一账户/券商暴露
- 房产占净资产比例

### 5.6 汇率风险

- 资产按币种拆分
- 负债按币种拆分
- 未来支出按币种拆分
- 房租收入按币种拆分
- 如果GBP/USD/CNY变动5%、10%，净资产和现金安全垫怎么变

---

## 6. 安全池框架

### 6.1 五层安全池

| 池子 | 说明 | 资金来源 |
|---|---|---|
| 生活安全池 | 覆盖6个月必要支出 | RMB现金 |
| 债务履约池 | 覆盖未来3-6个月贷款/信用卡 | GBP现金 |
| 税务准备池 | 为租金、投资收益等预留 | 待定 |
| 投资池 | 可承受波动的资金 | 股票/ETF |
| 机会池 | 闲置但可部署资金 | 超过以上池子的部分 |

"减少闲置现金"不等于盲目把现金投出去，而是先判断：这笔现金是不是其实承担了安全、债务、税务功能。

### 6.2 安全垫分层

| 层级 | 说明 | 包含 |
|---|---|---|
| T+0 可用现金 | 当天可用 | 银行活期余额 |
| 7天内可用资金 | 一周内可用 | 活期 + 部分货币基金 |
| 30天内可用资金 | 一个月内可用 | + 定期存款（可提前支取） |
| 低风险可变现资金 | 低风险可卖 | + 国债、货币基金 |
| 高波动可变现资金 | 波动大但能卖 | + 股票、ETF |
| 不适合用于短期现金流 | 流动性差 | + 房产、长期锁定资产 |

---

## 7. 报告系统

### 7.1 三种节奏

**周检（15分钟内完成）**
- 哪些账户需要更新
- 本周现金和信用卡是否正常
- 是否有大额异常变动
- 未来30天是否有账单/还款压力
- 投资组合是否有明显波动
- 汇率变化是否影响明显
- 本周1-3个建议动作

**月度CFO报告**
- 全球净资产
- China Living 安全垫
- UK Operations 现金流
- UK investment property 表现
- Investment domain 配置和集中度
- 税务材料状态
- 本月3个行动建议
- 数据完整度与置信度

**事件触发提醒**
- Barclays低于£300
- Barclays未来扣款不足
- Chase buffer低于目标
- RMB生活安全垫低于目标
- 信用卡/贷款due date未覆盖
- 房租未到账
- 账户数据过期
- 定存到期
- 汇率剧烈变动

### 7.2 报告置信度

每份报告包含：
- **数据完整度**：哪些账户已更新，哪些过期
- **数据新鲜度**：最后更新时间
- **估算项**：房产估值、定存、未出账信用卡
- **不确定项**：PDF提取不确定、缺少账单
- **结论置信度**：高/中/低

示例：
> "当前资产配置显示股票约40%，但IBKR UK和平安证券数据未更新，因此该比例为中等置信度。"

### 7.3 月度报告结构

1. 本月我的财务状态是更安全了，还是更脆弱了？
2. 净资产变化来自哪里：投资、现金、汇率、房租、贷款、消费？
3. 未来3-6个月有没有现金流风险？
4. 资产配置有没有偏离目标？
5. 哪些资产/币种/账户过于集中？
6. 有哪些税务或行政事项要提前准备？
7. 下个月最重要的3个动作是什么？

### 7.4 报告语言

保留三层语言：
- **原始数据语言**：来源是什么就保留什么（Barclays/IBKR用英文，招商/支付宝用中文）
- **结构化字段**：系统内部统一（amount、currency、account、category）
- **报告语言**：中文为主，但保留原始账户名、交易描述、金融术语

示例：
> "Amex Platinum 本期 statement balance 为 GBP 1,240.32，due date 为 2026-07-15。该账单会影响7月现金流。"

---

## 8. 可调规则引擎

### 8.1 规则配置

所有阈值写在 `rules.yaml`，用户可调：

```yaml
# 安全垫规则
rmb_living_reserve_months: 6
rmb_reserve_coverage_scope: "必要支出"  # 必要支出 / 必要+医疗保险 / 自定义

# 英国支付管线
barclays_minimum_balance: 300  # 可调
chase_buffer_months: 3  # 可调

# 投资集中度
single_stock_max_pct: 10
single_etf_max_pct: 15
single_market_max_pct: 40
single_broker_max_pct: 50
property_max_pct: 40

# 货币暴露
gbp_exposure_max_pct: 60
usd_exposure_max_pct: 40
cny_exposure_max_pct: 40

# 账户更新周期
bank_stale_days: 7
broker_stale_days: 7
property_valuation_stale_days: 90
```

### 8.2 规则应用

规则不写死，系统每次计算时读取当前规则值。

用户修改规则后，下次报告立即生效。

---

## 9. 数据模型

### 9.1 三层数据架构

```
YAML 配置（系统怎么理解你的财务世界）
        ↓
JSON 解析结果（某次导入/解析的现场记录）
        ↓
SQLite 核心账本（标准化后的财务数据）
```

**YAML：系统主配置**
- 账户、角色、规则
- 长期稳定，git追踪

**JSON：原始文档解析后的中间数据**
- PDF/statement/API解析结果
- 保留原始证据
- 支持人工校正

**SQLite：核心财务账本**
- 标准化后的事实数据
- 强一致性
- 支持审计

### 9.2 核心表结构

```sql
-- 账户主表（由 accounts.yaml 同步生成）
CREATE TABLE accounts (
    id TEXT PRIMARY KEY,
    institution TEXT NOT NULL,
    country TEXT NOT NULL,
    account_type TEXT NOT NULL,         -- 'current' | 'brokerage' | 'credit_card'
    currency TEXT NOT NULL,
    domain TEXT NOT NULL,               -- 'CHINA_LIVING' | 'UK_OPERATIONS' | 'INVESTMENT_CN' | etc
    role TEXT NOT NULL,                 -- 'PAYMENT_HUB' | 'LIQUIDITY_BUFFER' | etc
    minimum_balance REAL,               -- 可选，最低余额
    notes TEXT
);

-- 简单余额快照
CREATE TABLE snapshots (
    id INTEGER PRIMARY KEY,
    account_id TEXT NOT NULL REFERENCES accounts(id),
    date TEXT NOT NULL,
    balance REAL NOT NULL,
    source_file TEXT,
    source_file_hash TEXT,
    confidence TEXT DEFAULT 'confirmed', -- 'confirmed' | 'estimated' | 'rough' | 'expired' | 'unconfirmed'
    UNIQUE(account_id, date, source_file_hash)
);

-- 持仓明细
CREATE TABLE holdings (
    id INTEGER PRIMARY KEY,
    account_id TEXT NOT NULL REFERENCES accounts(id),
    date TEXT NOT NULL,
    ticker TEXT NOT NULL,
    quantity REAL NOT NULL,
    market_value REAL NOT NULL,
    currency TEXT NOT NULL,
    source_file TEXT,
    source_file_hash TEXT,
    confidence TEXT DEFAULT 'confirmed',
    UNIQUE(account_id, date, ticker, source_file_hash)
);

-- 房产主表
CREATE TABLE properties (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    type TEXT NOT NULL,                 -- 'self_occupied' | 'rental'
    country TEXT NOT NULL,
    currency TEXT NOT NULL
);

-- 房产估值历史
CREATE TABLE property_valuations (
    id INTEGER PRIMARY KEY,
    property_id TEXT NOT NULL REFERENCES properties(id),
    date TEXT NOT NULL,
    estimated_value REAL NOT NULL,
    source TEXT,
    confidence TEXT DEFAULT 'estimated',
    UNIQUE(property_id, date)
);

-- 贷款主表
CREATE TABLE loans (
    id TEXT PRIMARY KEY,
    linked_property_id TEXT REFERENCES properties(id),
    institution TEXT NOT NULL,
    currency TEXT NOT NULL,
    rate_type TEXT NOT NULL,            -- 'fixed' | 'floating'
    rate_value REAL,
    origination_date TEXT
);

-- 贷款余额历史
CREATE TABLE loan_balances (
    id INTEGER PRIMARY KEY,
    loan_id TEXT NOT NULL REFERENCES loans(id),
    date TEXT NOT NULL,
    balance REAL NOT NULL,
    source_file TEXT,
    source_file_hash TEXT,
    UNIQUE(loan_id, date, source_file_hash)
);

-- 出租房产收支
CREATE TABLE rental_transactions (
    id INTEGER PRIMARY KEY,
    property_id TEXT NOT NULL REFERENCES properties(id),
    date TEXT NOT NULL,
    type TEXT NOT NULL,                 -- 'income' | 'expense'
    category TEXT NOT NULL,             -- 'rent' | 'mortgage_interest' | 'maintenance' | etc
    amount REAL NOT NULL,
    currency TEXT NOT NULL,
    source_file TEXT,
    notes TEXT
);

-- 汇率历史
CREATE TABLE fx_rates (
    id INTEGER PRIMARY KEY,
    date TEXT NOT NULL,
    from_currency TEXT NOT NULL,
    to_currency TEXT NOT NULL,
    rate REAL NOT NULL,
    UNIQUE(date, from_currency, to_currency)
);

-- 原始文档索引
CREATE TABLE documents (
    id TEXT PRIMARY KEY,
    account_id TEXT REFERENCES accounts(id),
    file_path TEXT NOT NULL,
    file_type TEXT NOT NULL,            -- 'csv' | 'excel' | 'pdf' | 'api'
    statement_period TEXT,
    import_date TEXT NOT NULL,
    parser TEXT NOT NULL,
    confidence REAL,
    review_status TEXT DEFAULT 'pending' -- 'pending' | 'confirmed' | 'rejected'
);

-- 原始解析记录
CREATE TABLE source_records (
    id INTEGER PRIMARY KEY,
    document_id TEXT NOT NULL REFERENCES documents(id),
    source_type TEXT NOT NULL,          -- 'balance' | 'holding' | 'transaction' | 'valuation'
    raw_json TEXT NOT NULL,             -- 原始解析结果
    confidence REAL,
    mapped_entity_type TEXT,            -- 'snapshot' | 'holding' | 'transaction'
    mapped_entity_id INTEGER,
    review_status TEXT DEFAULT 'pending'
);

-- 规则配置（可选，也可用 YAML）
CREATE TABLE rules (
    id TEXT PRIMARY KEY,
    category TEXT NOT NULL,             -- 'safety_reserve' | 'concentration' | 'fx' | etc
    name TEXT NOT NULL,
    value REAL NOT NULL,
    unit TEXT,
    description TEXT,
    last_modified TEXT
);
```

### 9.3 YAML 配置示例

```yaml
accounts:
  - id: acct_barclays_current
    name: Barclays Current Account
    institution: Barclays
    country: UK
    account_type: current
    currency: GBP
    domain: UK_OPERATIONS
    role: PAYMENT_HUB
    minimum_balance: 300
    ingest:
      method: document
      parser: csv_generic
      config:
        file_pattern: "raw/barclays/*.csv"

  - id: acct_chase_current
    name: Chase Current Account
    institution: Chase
    country: UK
    account_type: current
    currency: GBP
    domain: UK_OPERATIONS
    role: LIQUIDITY_BUFFER
    ingest:
      method: document
      parser: csv_generic

  - id: acct_ibkr_us
    name: IBKR US
    institution: Interactive Brokers US
    country: US
    account_type: brokerage
    currency: USD
    domain: INVESTMENT_US
    role: INVESTMENT
    ingest:
      method: api
      parser: ibkr_flex_query
      config:
        token_env: IBKR_US_FLEX_TOKEN
        query_id_env: IBKR_US_FLEX_QUERY_ID

  - id: acct_ibkr_uk
    name: IBKR UK
    institution: Interactive Brokers UK
    country: UK
    account_type: brokerage
    currency: GBP
    domain: INVESTMENT_UK
    role: INVESTMENT
    ingest:
      method: api
      parser: ibkr_flex_query
      config:
        token_env: IBKR_UK_FLEX_TOKEN
        query_id_env: IBKR_UK_FLEX_QUERY_ID

  - id: acct_cmb_china
    name: 招商银行
    institution: 招商银行
    country: CN
    account_type: current
    currency: CNY
    domain: CHINA_LIVING
    role: LIVING_RESERVE
    ingest:
      method: document
      parser: csv_generic

  - id: acct_alipay
    name: 支付宝
    institution: 支付宝
    country: CN
    account_type: current
    currency: CNY
    domain: CHINA_LIVING
    role: LIVING_EXPENSE
    ingest:
      method: document
      parser: csv_generic

properties:
  - id: prop_uk_rental_1
    name: UK Rental Property
    type: rental
    country: UK
    currency: GBP

loans:
  - id: loan_uk_btl_1
    linked_property_id: prop_uk_rental_1
    institution: "..."
    currency: GBP
    rate_type: floating
```

---

## 10. 关键设计说明

### 10.1 账户角色决定提醒逻辑

提醒不是基于"余额低"，而是基于"这个账户承担什么责任"。

示例：
> "NatWest是贷款还款账户，未来14天有£X mortgage payment，但当前余额不足。虽然你总现金充足，但不在正确账户中。"

### 10.2 净资产不等于可用钱

系统特别强调：
- **liquid assets** 可立即动用资产
- **committed cash** 已承诺支出
- **runway** 家庭现金安全垫
- **debt service coverage** 偿债覆盖能力

### 10.3 资产准确度

每个资产支持准确度等级：
- **精确**：来自 statement / CSV / API
- **近期估算**：手动输入，30天内确认
- **粗略估算**：知道大概比例或金额
- **过期**：超过更新周期
- **未确认**：系统推断但未确认

报告里可以说：
> "当前资产配置显示股票约40%，但IBKR UK和平安证券数据未更新，因此该比例为中等置信度。"

### 10.4 三层本位币视图

**第一层：本位币净资产视图**
- 可选 GBP 或 CNY 作为主显示币种
- 用来看整体净资产

**第二层：原币种安全视图**
- GBP 现金够不够覆盖贷款
- GBP 现金够不够覆盖信用卡
- GBP 房租延迟时是否安全
- 是否需要卖 USD 股票或换汇

**第三层：汇率压力测试**
- GBP 对 USD 下跌 10%
- GBP 对 CNY 下跌 10%
- 美元资产涨跌和汇率同时变化

### 10.5 出租房产"小生意"模型

`rental_transactions` 表按月/按笔记录收支，可以算出三个关键指标：
- **毛租金收益率** = 年租金收入 / 房产估值
- **净收益率** = （年租金 - 维护 - 中介费 - 保险 - 空置损失）/ 房产估值
- **现金回报率** = （净收益 - 按揭利息）/ 已投入自有资金

### 10.6 税务定位：税务资料中枢

第一版不做税务计算，只做三件事：
1. **归档税务相关材料**：IBKR annual statement、dividend report、interest statement、房租收入记录等
2. **标记税务事件**：股票卖出、股息、利息、租金收入、房产费用、大额换汇
3. **在月报和年报中提醒**："本年度已有X类税务事件，相关文件是否已归档"

### 10.7 数据层：Balance-first + Transaction-ready

**Balance-first 数据线**（MVP核心）
- 回答"我现在有什么"
- 包括现金、股票、ETF、定存、房产、贷款、信用卡应还款

**Transaction-ready 数据线**（预留）
- 回答"钱是怎么变化的"
- 第一版不要求完整，但要允许未来导入后逐步补齐

### 10.8 去重与失败处理

每次导入的原始文件计算 hash，配合 `UNIQUE(account_id, date, source_file_hash)` 约束防止重复导入。解析失败时程序应中断并报告具体原因，而不是跳过或用估算值填补。

---

## 11. 已确认的关键设计决策

| 决策项 | 结论 |
|---|---|
| 产品定位 | 个人财务体检系统，不是记账工具 |
| 核心价值 | 每周15分钟维护成本，换取可信全景+健康诊断+改进建议 |
| 本位币 | CNY 仅用于汇总展示，区分"账面价值"和"可调配价值" |
| 出租房产建模 | 当小生意处理：单独记录收支，计算真实收益率 |
| 历史数据 | 要回填：尽量导入过去的对账单 |
| 部署 | 完全本地运行，数据不出本机 |
| 存储 | SQLite 单文件 + 原始文件按机构/年月归档 |
| 配置管理 | YAML 管账户/角色/规则，SQLite 管事实数据 |
| 安全垫 | RMB生活安全垫独立计算，不与全球净资产混在一起 |
| GBP支付管线 | Barclays是payment hub，Chase是buffer |
| USD资产 | 作为完全投资资金，不计入生活安全垫 |
| 报告频率 | 周检+月度CFO报告+事件触发提醒 |
| 报告置信度 | 每份报告包含数据完整度、新鲜度、估算项、不确定项 |
| 日常提醒 | 只处理高确定性、高行动价值的事 |
| 规则引擎 | 所有阈值可调，默认给建议 |
| 税务定位 | 税务资料中枢，不做税务计算 |
| 数据导入 | 第一版手动/半自动，预留Transaction-ready扩展 |
| 资产准确度 | 支持精确/近期估算/粗略估算/过期/未确认 |
| 报告语言 | 中文为主，保留原始账户名和金融术语 |

---

## 12. 非目标（MVP阶段明确不做）

- 不做自动登录网银/券商抓取数据（安全权衡后放弃，用手动导出+解析代替）
- 不做多设备同步、不做多用户
- 不做税务计算（跨境税务规则复杂度足够单独立项）
- 不做投资建议/择时，只做现状分析 + 风险提示
- 不做消费记账（除非大额消费、固定支出、异常支出）
- 新闻相关性判断不把持仓明细发送给外部 API

---

## 13. 待验证事项

- IBKR Flex Query 的历史回填范围
- 历史汇率来源对 CNY 的覆盖完整性
- PDF 结构化抽取用本地模型还是云端 API
- 中国银行对账单实际样例
- Barclays/Chase/Amex 等 UK 账户的实际对账单格式

---

## 14. MVP完成标准

- [ ] IBKR UK + US 通过 Flex Query 自动拉取持仓和现金
- [ ] UK 银行 CSV、至少一个中国银行对账单可解析入库
- [ ] 历史数据回填至少覆盖过去12个月
- [ ] 净资产汇总报表：CNY展示 + 多币种分列
- [ ] 出租房产收益率报表
- [ ] RMB生活安全垫独立计算
- [ ] GBP支付管线监控
- [ ] 周检报告 + 月度CFO报告
- [ ] 事件触发提醒
- [ ] 解析失败有明确报错，不产生静默错误数据
