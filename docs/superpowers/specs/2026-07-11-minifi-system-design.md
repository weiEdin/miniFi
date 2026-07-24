# miniFi 系统设计文档

> 本文档是 miniFi 个人财务体检系统的完整技术设计，基于 2026-07-11 的头脑风暴讨论形成。

## 1. 产品定位

**个人财务体检系统**（非记账工具、非投资工具）。

核心价值：每周花 15 分钟维护数据，换取可信的财务全景、健康诊断和可执行建议。

### 核心问题

1. 我的财务全景是否可信？
2. 我的财务健康度如何？
3. 哪些地方正在变差？
4. 哪些地方可以改进？
5. 哪些数据需要我补充，才能让判断更可靠？

### 产品原则

- 先保证账清楚，再保证现金流安全，再评估风险，最后才谈投资机会
- 报告要带置信度（数据完整度、新鲜度、估算项、不确定项）
- 不追求"每笔消费精确分类"，优先做好"资产、负债、现金流、风险、行动建议"
- 所有阈值可调（默认给建议，但用户可修改）

---

## 2. 技术栈

| 层级 | 技术选型 | 理由 |
|------|---------|------|
| **后端** | Python 3.11+ / FastAPI | 数据处理生态最强（pandas、pdfplumber） |
| **前端** | React 18 + TypeScript + Vite | shadcn/ui 完美适配 Monzo 风格 |
| **UI 组件** | shadcn/ui + Radix + Tailwind CSS | 简洁、可定制、无依赖锁定 |
| **图表** | Recharts | React 原生集成 |
| **状态管理** | Zustand | 轻量、简洁 |
| **数据库** | SQLite (SQLAlchemy ORM) | 单文件、本地优先、零运维 |
| **数据库迁移** | Alembic | 管理 schema 变更，支持历史数据迁移 |
| **配置校验** | Pydantic | YAML 配置文件 schema 校验（FastAPI 已依赖） |
| **CLI** | Click | Python 标准 CLI 框架 |
| **PDF 解析** | pdfplumber + pymupdf | 支持文本型和扫描型 PDF |
| **汇率数据** | Frankfurter API | ECB 发布参考汇率，支持 CNY |

---

## 3. 系统架构

```
React Web UI (Monzo风格, 卡片布局)
        |
    REST API
        |
FastAPI 后端
        |
Python 核心引擎 (可插拔插件架构)
        |
SQLite + 文件系统
```

### 目录结构

```
miniFi/
├── config/                  # 用户配置
│   ├── accounts.yaml
│   ├── rules.yaml
│   ├── reports.yaml
│   └── settings.yaml        # 全局设置（汇率、告警推送等）
├── src/
│   ├── core/                # 核心引擎
│   ├── plugins/             # 可插拔插件
│   │   ├── assets/
│   │   ├── ingestors/
│   │   ├── analyzers/
│   │   └── reporters/
│   ├── api/                 # FastAPI 路由
│   └── cli/                 # CLI 命令
├── web/                     # React 前端
└── data/                    # 数据目录
    ├── raw/{account_name}/  # 待处理（每个账户一个文件夹）
    ├── processing/          # 处理中（同 raw 结构）
    ├── processed/           # 已处理（同 raw 结构）
    ├── failed/              # 失败（同 raw 结构）
    ├── parsed/              # 解析后的 JSON
    └── miniFi.db
```

---

## 4. 可插拔插件架构

### 四个可扩展点

| 插件类型 | 基类 | 注册方式 | 用途 |
|---------|------|---------|------|
| **资产类型** | `AssetBase` | `@register_asset("type")` | 定义资产类型的余额、持仓、流动性 |
| **数据导入** | `IngestorBase` | `@register_ingestor("name")` | 解析 CSV/PDF/API 数据 |
| **健康分析** | `AnalyzerBase` | `@register_analyzer("dim")` | 分析六个健康维度 |
| **报告生成** | `ReporterBase` | 配置驱动 | 生成周报、月报、告警 |

### 扩展方式

- **新增资产类型**：在 `plugins/assets/` 添加 AssetBase 子类，用 `@register_asset` 注册，在 `accounts.yaml` 引用
- **新增导入器**：在 `plugins/ingestors/` 添加 IngestorBase 子类，用 `@register_ingestor` 注册
- **新增分析维度**：在 `plugins/analyzers/` 添加 AnalyzerBase 子类，用 `@register_analyzer` 注册，自动出现在 Dashboard

---

## 5. 数据模型

### MVP 阶段：JSON + 核心列

MVP 阶段使用单表 + JSON 属性字段，快速验证。后续字段稳定后迁移到类型独立表。

```sql
CREATE TABLE assets (
    id TEXT PRIMARY KEY,
    account_id TEXT NOT NULL,
    asset_type TEXT NOT NULL,
    name TEXT NOT NULL,
    currency TEXT NOT NULL,
    country TEXT,
    domain TEXT,
    liquidity_tier TEXT,
    quantity REAL DEFAULT 1,
    unit_price REAL,
    market_value REAL,
    confidence TEXT DEFAULT 'confirmed',
    last_updated TEXT,
    source_file TEXT,
    attributes JSON DEFAULT '{}',
    UNIQUE(account_id, asset_type, name)
);

CREATE TABLE asset_snapshots (
    id INTEGER PRIMARY KEY,
    asset_id TEXT NOT NULL REFERENCES assets(id),
    date TEXT NOT NULL,
    quantity REAL,
    unit_price REAL,
    market_value REAL,
    currency TEXT NOT NULL,
    event_data JSON DEFAULT '{}',
    confidence TEXT DEFAULT 'confirmed',
    source_file TEXT,
    source_file_hash TEXT,
    UNIQUE(asset_id, date, source_file_hash)
);

CREATE TABLE fx_rates (
    id INTEGER PRIMARY KEY,
    date TEXT NOT NULL,
    from_currency TEXT NOT NULL,
    to_currency TEXT NOT NULL,
    rate REAL NOT NULL,
    UNIQUE(date, from_currency, to_currency)
);

CREATE TABLE documents (
    id TEXT PRIMARY KEY,
    account_id TEXT REFERENCES accounts(id),
    file_path TEXT NOT NULL,
    file_type TEXT NOT NULL,
    statement_period TEXT,
    import_date TEXT NOT NULL,
    parser TEXT NOT NULL,
    confidence REAL,
    review_status TEXT DEFAULT 'pending'
);

CREATE TABLE source_records (
    id INTEGER PRIMARY KEY,
    document_id TEXT NOT NULL REFERENCES documents(id),
    source_type TEXT NOT NULL,
    raw_json TEXT NOT NULL,
    confidence REAL,
    review_status TEXT DEFAULT 'pending'
);

-- 用户反馈与执行记录
CREATE TABLE action_log (
    id INTEGER PRIMARY KEY,
    date TEXT NOT NULL,
    category TEXT NOT NULL,           -- 'transfer', 'rebalance', 'alert_response'
    subcategory TEXT,                 -- 'internal_transfer', 'fx_transfer', 'investment'
    account_id TEXT,
    amount REAL,
    currency TEXT,
    description TEXT,
    related_asset_ids TEXT,           -- JSON 数组，关联的资产 ID
    confidence REAL DEFAULT 1.0,
    source TEXT DEFAULT 'manual',     -- 'manual', 'auto_detected'
    status TEXT DEFAULT 'pending'     -- 'pending', 'completed', 'expired'
);

-- 账户表（用于查询过滤和关联）
CREATE TABLE accounts (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    institution TEXT,
    country TEXT,
    account_type TEXT NOT NULL,       -- 'current', 'savings', 'brokerage', 'credit_card', 'investment'
    currency TEXT NOT NULL,
    domain TEXT,
    role TEXT,                        -- 'PAYMENT_HUB', 'LIQUIDITY_BUFFER', 'INVESTMENT' 等
    asset_type TEXT,                  -- 元数据分组
    owner TEXT DEFAULT 'wei',
    created_at TEXT NOT NULL,
    updated_at TEXT
);
```

### 迁移路径

使用 Alembic 管理数据库 schema 变更，支持版本化迁移和历史数据回溯。

当某个资产类型的 `attributes` JSON 超过 5 个字段时，拆分为独立表 + assets_summary 视图。迁移时前端查询字段名不变，几乎无感。

### 基准货币原则

- **基准货币 = CNY**（所有账户都是中国大陆，最方便）
- **原始货币不可变**：存入/导出时不转换，始终保留原始数值
- **转换仅发生在展示层**：汇总、比较、图表时才进行汇率转换
- **汇率数据源**：Frankfurter API（ECB 发布，支持 CNY，免费，T+1 更新）

### 账户配置示例

```yaml
# config/accounts.yaml
owner: wei  # 默认所有者（多用户时可按账户覆盖）
accounts:
  - id: acct_barclays
    name: Barclays Current Account
    institution: Barclays
    country: UK
    account_type: current
    currency: GBP
    domain: UK_OPERATIONS
    role: PAYMENT_HUB
    asset_type: cash              # 元数据，用于分组分析
    rules:
      alerts:
        balance_below: 300
        balance_critical: 100
      staleness_days: 7
    ingest:
      method: document
      parser: pdf_uk_bank

  - id: acct_chase
    name: Chase Current Account
    institution: Chase
    country: UK
    account_type: current
    currency: GBP
    domain: UK_OPERATIONS
    role: LIQUIDITY_BUFFER
    asset_type: cash
    rules:
      alerts:
        balance_below: 500
        buffer_months: 2
    ingest:
      method: document
      parser: csv_generic

  - id: acct_cmb
    name: 招商银行
    institution: 招商银行
    country: CN
    account_type: current
    currency: CNY
    domain: CHINA_LIVING
    role: LIVING_RESERVE
    asset_type: cash
    rules:
      alerts:
        balance_below: 50000
        staleness_days: 14
    ingest:
      method: document
      parser: csv_cmb

  - id: acct_ibkr_us
    name: IBKR US
    institution: Interactive Brokers US
    country: US
    account_type: brokerage
    currency: USD
    domain: INVESTMENT_US
    role: INVESTMENT
    asset_type: brokerage
    ingest:
      method: api
      parser: ibkr_flex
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
    asset_type: brokerage
    ingest:
      method: api
      parser: ibkr_flex
      config:
        token_env: IBKR_UK_FLEX_TOKEN
        query_id_env: IBKR_UK_FLEX_QUERY_ID

  - id: acct_amex
    name: Amex
    institution: American Express
    country: UK
    account_type: credit_card
    currency: GBP
    domain: UK_OPERATIONS
    role: CREDIT_CARD
    asset_type: credit_card
    ingest:
      method: document
      parser: pdf_uk_bank
```

---

## 6. 解耦的规则系统

### 规则分层

```
全局默认规则 (rules.yaml)
    -> 覆盖
账户级规则 (accounts.yaml)
    -> 覆盖
资产级规则 (单个资产的 attributes)
    ->
Analyzer 只读 RuleEngine，不感知来源
```

### 规则定义

```python
@dataclass
class RuleDefinition:
    rule_id: str           # "barclays_min_balance"
    rule_type: str         # "threshold" | "ratio" | "staleness" | "custom"
    default_value: Any
    unit: str              # "GBP" | "months" | "days" | "ratio"
    scope: str             # "account" | "asset" | "global"
    description: str
    related_analyzer: str  # "operational"
```

### 规则与 Analyzer 解耦

- Rule 有 rule_id 和 rule_type
- Analyzer 有 analyzer_id 和 required_rules
- RuleEngine 读取映射关系，匹配 rule_level 和 analyzer
- Analyzer 不直接引用具体规则，只通过 RuleEngine.get() 获取

### 内部转账识别规则（可配置）

```yaml
# rules.yaml 中的 transfer_matching 部分
transfer_matching:
  enabled: true
  rules:
    - name: same_owner_same_currency
      conditions:
        owner_match: true
        currency_match: true
        time_window_hours: 24
        amount_tolerance_percent: 5
      auto_match: true  # 系统自动匹配

    - name: cross_currency_transfer
      conditions:
        owner_match: true
        currency_match: false
        time_window_hours: 48
        fx_rate_deviation_percent: 10
      auto_match: false  # 需要用户确认
```

---

## 7. 健康分析引擎

### 六个维度

| 维度 | 核心判断逻辑 | 规则示例 |
|------|-------------|---------|
| **全景可信度** | 检查各账户数据新鲜度 | 数据超过 7 天 -> yellow，超过 30 天 -> red |
| **流动性** | 可用现金 / 月必要支出 | > 6 月 -> green，3-6 月 -> yellow，< 3 月 -> red |
| **现金流** | 月收入 vs 月固定支出 | 收入 > 支出 1.5x -> green，< 1x -> red |
| **负债** | 总负债 / 可用资产 | < 30% -> green，30-50% -> yellow，> 50% -> red |
| **集中度** | 单一资产/币种/市场占比 | 最大单一 < 20% -> green，> 40% -> red |
| **操作** | 检查未处理事项 | 无待处理 -> green，有逾期 -> red |

### 复合健康评分

**独立聚合层**（不是第七个 Analyzer），在所有维度分析完成后运行：

```python
@dataclass
class HealthScore:
    total: float          # 0-100
    dimensions: dict[str, DimensionScore]  # 各维度得分
    confidence: float     # 0-1，数据完整度加权
```

评分规则：
1. 每个维度映射到 0-100 分
2. 按数据置信度加权平均
3. 最终得分 = 原始得分 × 数据完整度系数（如 50% 数据缺失，得分打 5 折）
4. 置信度等级：`high` (>80% 数据) / `medium` (50-80%) / `low` (<50%)

### 房产处理原则

- **总资产**：包含房产净值（贷款前估值 - 剩余贷款）
- **流动性告警**：排除房产（`liquidity_tier = "illiquid"`）
- **集中度告警**：排除房产（房产本身不是可交易资产）
- **配置方式**：复用 `liquidity_tier` 字段，无需新增字段

### 现金流分析（余额差值法）

不解析交易流水，只对比前后两次快照余额：

```python
def calculate_cashflow(snapshot_n: FinancialSnapshot, snapshot_n_1: FinancialSnapshot) -> Cashflow:
    income = sum(末月余额) - sum(月初余额) + sum(本月支出)  # 间接计算
    expense = sum(本月支出)  # 从交易记录或手动输入
    return Cashflow(income=income, expense=expense, net=income-expense)
```

**内部转账噪音过滤**：
- 识别规则（可配置）：
  - 同一所有者、同币种、24h 内、金额匹配（±5%）、不同账户
  - 支持用户标记和系统推断（首月人工标注，后续自动识别）
- 转账不计入收入/支出，仅记录为 `action_log` 中的 `transfer` 类型

---

## 8. 配置化报告系统

### 报告模板配置

报告的内容和逻辑完全通过 YAML 配置，不硬编码在代码中。

```yaml
report_templates:
  weekly_check:
    name: "周检报告"
    schedule: "weekly"
    sections:
      - id: data_freshness
        title: "数据新鲜度"
        analyzer: completeness
        display: summary
      - id: cash_status
        title: "现金与信用卡"
        analyzer: liquidity
        display: detail
      - id: suggestions
        title: "本周建议"
        analyzer: all
        display: list
        max_items: 3
```

### 章节配置字段

| 字段 | 说明 | 可选值 |
|------|------|--------|
| `id` | 章节唯一标识 | 字符串 |
| `title` | 章节标题 | 字符串 |
| `analyzer` | 关联的 Analyzer | `completeness` / `liquidity` / ... / `all` |
| `display` | 显示方式 | `summary` / `detail` / `chart` / `alert` / `timeline` / `list` |
| `filter` | 数据过滤条件 | 安全过滤表达式 |
| `max_items` | 最大条目数 | 整数 |

### 安全过滤表达式

报告中的过滤条件使用安全的字段匹配 DSL，禁止使用 Python `eval`：

```yaml
# 安全的过滤表达式
filter: "domain == 'UK_OPERATIONS' AND asset_type == 'cash'"

# 支持的操作符
# ==, !=, >, <, >=, <=, IN, AND, OR, NOT
# 支持的字段：domain, asset_type, currency, country, account_type
```

---

## 9. 数据导入管道

### 文件管理

文件按账户组织，每个账户有自己的文件夹：

```
data/raw/{account_name}/        # 待处理（用户放入）
data/processing/{account_name}/ # 正在处理
data/processed/{account_name}/  # 处理成功（归档）
data/failed/{account_name}/     # 处理失败（待修复）
data/parsed/{account_name}/     # 解析后的 JSON
```

`account_name` 来自 `accounts.yaml` 中账户的 `name` 字段（小写、去空格）。

`asset_type` 是元数据分组字段，用于数据处理和汇总时按类型聚合，不用于文件组织。

### 导入流程

```
用户放入 raw/{account_name}/
    -> minifi import
    -> 检测新文件 -> 移到 processing/{account_name}/
    -> 解析成功？ -> 移到 processed/{account_name}/ + 写入 DB
    -> 失败 -> 移到 failed/{account_name}/ + 记录错误
```

### 解析器插件

```python
class IngestorBase(ABC):
    @abstractmethod
    def detect(self, file_path: str) -> bool: ...

    @abstractmethod
    def parse(self, file_path: str) -> list[SourceRecord]: ...
```

### 导入方式

| 方式 | 适用账户 | 触发方式 |
|------|---------|---------|
| **CSV 解析** | CMB、部分 UK 银行 | 用户放入 raw/ 目录 |
| **PDF 解析** | UK 银行（Barclays 等） | 用户放入 raw/ 目录 |
| **API 拉取** | IBKR | 定时任务或手动触发 |
| **手动输入** | 房产估值、定存信息 | Web UI 表单 |

---

## 10. Web UI 设计

### 设计风格

Monzo 欧洲网页风格：大量留白、卡片式布局、柔和渐变色、圆角阴影、避免数据堆砌。

### Dashboard

- 净资产总览（大数字 + 趋势图）
- 六维健康卡片网格（状态指示器）
- 资产分布饼图
- 需关注事项列表

### 模块 Tab

- 每种资产类型有自己的 Tab
- 数据导入放在每个资产自己的 Tab 中
- 点击账户卡片展开详情（余额、趋势图、导入入口）

### 前端组件

```
web/src/components/
├── ui/              # shadcn/ui 基础组件
├── dashboard/       # 仪表盘组件
├── assets/          # 资产组件
└── reports/         # 报告组件
```

### API 接口

```
GET    /api/dashboard
GET    /api/assets
GET    /api/health
GET    /api/reports
POST   /api/import
GET    /api/rules
PUT    /api/rules/{rule_id}
```

---

## 11. 开发阶段

| 阶段 | 里程碑 | 交付物 |
|------|--------|--------|
| **Phase 0** | 项目脚手架 | 目录结构、配置、CLI 入口 |
| **Phase 1** | 数据基础设施 | DB schema、RuleEngine、PluginRegistry |
| **Phase 2** | 数据导入 | CSV 解析器、文件管理、导入命令 |
| **Phase 3** | 健康分析 | 六个 Analyzer、HealthReport |
| **Phase 4** | Web UI 基础 | Dashboard、资产页面、导入页面 |
| **Phase 5** | 报告系统 | 周报、月报、静态导出 |
| **Phase 6** | PDF 解析 | UK 银行 PDF 解析器 |
| **Phase 7** | IBKR 集成 | IBKR API 拉取、Flex Query 解析 |

---

## 12. CLI 接口

```bash
minifi serve                  # 启动 API + Web UI
minifi import                 # 导入所有待处理文件
minifi import raw/cmb/        # 导入指定目录
minifi import --retry-failed  # 重试失败文件
minifi report weekly          # 生成周报
minifi report monthly         # 生成月报
minifi report --format html   # 导出 HTML
minifi rules list             # 查看所有规则
minifi rules set <id> <value> # 设置规则值
minifi status                 # 查看系统状态
minifi doctor                 # 检查配置引用一致性（accounts/rules/reports）
```
