# miniFi 设计改进方案 v2

> 基于 2026-07-11 系统设计文档 + Phase 0-1 计划的评审反馈整理，结合已确认的四个决策落地。

## 已确认的决策

| # | 决策 |
|---|------|
| 1 | 现金流分析：用余额差值法推算（不做交易流水解析） |
| 2 | 房产：计入总资产（资产负债表的固定资产），不参与集中度/流动性告警 |
| 3 | 六个健康维度：需要汇总成一个综合评分 |
| 4 | Base currency：CNY |
| 5 | 数据库 schema 变更接入 Alembic 管理迁移 |
| 6 | 三份 YAML 配置文件加 Pydantic schema 校验 |
| 7 | 跨文件字符串引用（`analyzer_id` 等）统一做 `minifi doctor` 校验 |
| 8 | 新增全局设置文件 `config/settings.yaml` |
| 9 | `account` 增加 `owner` 字段 |

（已核实 Frankfurter API 支持 CNY——它是 ECB 发布参考汇率覆盖的 31 种货币之一，所以原方案里选它做汇率数据源不用换。）

---

## 一、扩展性建议

### 1.1 复用 `liquidity_tier`，不为"固定资产排除"新增字段

决策 2 正好验证了原设计里 `AssetBase.get_liquidity_tier()` 这个字段的价值——房产只要返回 `"illiquid"`，就能被集中度/流动性分析器自动排除，不需要改分析器代码。以后加车、收藏品、私募股权这类固定/低流动性资产，走同一套机制即可，不用每加一种类型就给 schema 加一个专用开关字段。这是"资产类型可插拔"这个设计初衷的一次很好的验证。

### 1.2 综合评分做成独立的聚合层，不做成"第七个 Analyzer"

六个 Analyzer 的契约是"输入 `FinancialSnapshot`，输出单一维度结果"，而综合评分依赖的是**其他 Analyzer 的输出**，属于不同的抽象层级。建议放在 `HealthReport` 组装阶段做一个独立的聚合函数，而不是塞进 `AnalyzerBase` 体系——否则会破坏这个接口目前"只读 snapshot、互不感知"的干净边界，以后想替换聚合算法（比如从加权平均换成"木桶效应取最低分"）也会更麻烦。

### 1.3 "原始币种不可变"原则，保护未来换 base currency 的自由度

`assets` / `asset_snapshots` 永远存原始币种 + 金额，转换到 base currency 是**纯展示层/查询层的计算**，从不落库。这样以后想换 base currency（比如加了新的资产所在国、或者干脆想换算口径），不需要重新导入任何历史数据，重新跑一遍 FX 转换即可。这条原则现在就该写进开发规范，越早遵守成本越低。

### 1.4 内部转账识别规则做成可配置参数，不写死逻辑

余额差值法要不产生太多噪声，核心是"识别账户间转账"。这个识别逻辑（匹配窗口、金额容差）应该是 `rules.yaml` 里可调的参数，而不是硬编码在 `CashflowAnalyzer` 里——账户数量和转账模式会随时间变化（比如以后新开一张卡），规则要跟着调,不该动代码。

### 1.5 现在就给 account 留一个 `owner` 字段（已确认）

即使目前是纯个人系统，如果以后配偶或家庭成员的账户也要接入，`account` 级别现在补一个 `owner` 字段（默认值 `wei`），成本几乎为零，但能避免以后一次破坏性迁移（所有历史数据要回填 owner）。这是典型的"现在多打一行字，以后省一次大重构"。字段定义见 2.8 的 `AccountConfig`。

### 1.6 报告 filter 表达式建议改成安全的字段匹配 DSL

`reports.yaml` 里 `filter: "domain == 'CHINA_LIVING'"` 现在是裸 Python 表达式字符串，个人工具场景风险不大，但如果以后想加"异常检测"型报告（比如"哪些资产本月波动超过 X%"），继续这种模式意味着每处都要写 eval 字符串，出错只能等报告生成时才发现。建议做成结构化的 `{field, op, value}` 三元组（YAML 里表达为字段=值即可），解析层做白名单字段校验，复用成本低很多。

---

## 二、具体改进落地

### 2.1 现金流：余额差值法 + 内部转账噪声过滤

**设计要点：** 余额差值天然的问题是分不清"消费/收入"和"自己账户间的转账"。加一个轻量的内部转账识别规则，把匹配到的转账对排除出现金流统计。

```yaml
# rules.yaml 新增
cashflow:
  internal_transfer_matching:
    enabled: true
    match_window_days: 3        # 两笔变动的日期容差
    amount_tolerance_pct: 0.02  # 容许手续费/即时汇率造成的误差
  confidence_cap: estimated      # 现金流维度的结果上限只能是"估算"，不可能是"confirmed"
```

```python
# CashflowAnalyzer 核心逻辑（伪代码，非最终实现）
def analyze(self, snapshot):
    deltas = compute_cash_deltas(snapshot, period="last_30_days")  # [(account_id, date, delta), ...]
    internal, external = split_internal_transfers(
        deltas,
        window_days=rules.get("cashflow.internal_transfer_matching.match_window_days"),
        tolerance_pct=rules.get("cashflow.internal_transfer_matching.amount_tolerance_pct"),
    )
    net_income = sum(d for d in external if d > 0)
    net_expense = sum(-d for d in external if d < 0)
    return HealthDimension(
        name="现金流", status=..., score=...,
        confidence="estimated",  # 永远标注为估算
        summary=f"基于账户余额变化估算，已排除 {len(internal)} 笔疑似内部转账",
    )
```

一次性大额支出（比如还房贷本金）如果没有匹配到对手账户，仍会被计入"支出"——这是符合预期的，只是要在报告文案里提醒"这可能是一次性大额事件，不代表常态月支出"。

### 2.2 房产：计入净资产，但排除出集中度/流动性告警

不需要改 schema。只需要：

1. `RealEstateAsset(AssetBase)` 的 `get_liquidity_tier()` 固定返回 `"illiquid"`。
2. `ConcentrationAnalyzer` 和 `LiquidityAnalyzer` 的分母/分子口径显式排除 `liquidity_tier == "illiquid"` 的资产；净资产总览（Dashboard 大数字）继续用**全部资产**（含房产）求和。

```python
# ConcentrationAnalyzer（伪代码）
def analyze(self, snapshot):
    liquid_assets = [a for a in snapshot.assets if a.liquidity_tier != "illiquid"]
    total_liquid = sum(a.market_value_in_base for a in liquid_assets)
    max_single = max(a.market_value_in_base for a in liquid_assets) / total_liquid
    ...  # 房产完全不参与这个计算

# 净资产总览（Dashboard/报告）
net_worth = sum(a.market_value_in_base for a in snapshot.assets) - total_liabilities  # 含房产
```

建议同时在 `rules.yaml` 里显式声明"可用现金"包含哪些流动性档位，避免以后新增资产类型时口径漂移：

```yaml
liquidity:
  included_tiers: ["T+0", "7d"]   # 用于"可用现金/月支出"计算的资产范围
```

### 2.3 综合健康分数

好消息是 `HealthDimension` 这个 dataclass 已经有 `score: float # 0-100` 字段，基础设施是现成的，只缺一个聚合函数。

```yaml
# rules.yaml 新增
composite_score:
  weights:
    completeness: 0.15
    liquidity: 0.20
    cashflow: 0.15
    debt: 0.20
    concentration: 0.15
    operational: 0.15
  bands:
    green_min: 80
    yellow_min: 60
  min_dimensions_required: 4   # 有效维度数不足时，不生成总分，只提示"数据不足"
```

```python
@dataclass
class CompositeScore:
    score: float | None
    status: str  # "green" | "yellow" | "red" | "gray"
    dimensions_included: int
    dimensions_total: int
    note: str = ""

def compute_composite_score(dimensions: list[HealthDimension], rules: RuleEngine) -> CompositeScore:
    weights = rules.get("composite_score.weights")
    bands = rules.get("composite_score.bands")
    min_required = rules.get("composite_score.min_dimensions_required")

    scored = [d for d in dimensions if d.status != "gray"]
    if len(scored) < min_required:
        return CompositeScore(None, "gray", len(scored), len(dimensions),
                               note="有效维度不足，暂不生成总分")

    total_weight = sum(weights[d.name] for d in scored)
    weighted = sum(d.score * weights[d.name] for d in scored) / total_weight
    status = "green" if weighted >= bands["green_min"] else \
              "yellow" if weighted >= bands["yellow_min"] else "red"
    return CompositeScore(weighted, status, len(scored), len(dimensions))
```

关键设计点：**gray（数据不足）维度不参与加权，也不能悄悄按 0 分计入**，否则一个维度因为数据缺失就会把总分拖垮，误导判断。总分展示时要带上"基于 N/6 个维度"的注脚。

### 2.4 Base currency = CNY 落地

`base_currency: CNY` 写入 2.9 新增的全局设置文件 `config/settings.yaml`。围绕它：

- FX 转换只在查询/报告生成时发生，`assets`/`asset_snapshots` 里的 `currency`/`market_value` 字段保持原币种不变（呼应扩展性建议 1.3）。
- `fx_rates` 表结构本身不用改，`(date, from_currency, to_currency)` 已经支持任意方向。
- 汇率拉取建议做成独立的 **system ingestor**（不是用户放文件触发，而是 `minifi fx sync` 或在生成报告前自动检测缺口日期并补齐），因为它的触发方式跟银行对账单导入完全不同。

```bash
minifi fx sync --from 2026-01-01   # 补齐历史汇率缺口
minifi report weekly               # 生成报告前自动检查/补齐汇率
```

### 2.5 跨文件引用统一校验：`minifi doctor`（已确认）

这一层管的是**跨文件**的引用关系是否成立，跟 2.8 的 Pydantic 校验分工不同：Pydantic 管"单个 YAML 文件内部格式对不对"（字段类型、必填项），`minifi doctor` 管"文件之间互相引用的字符串是否真实存在"，两者互补，缺一不可。

`IngestorRegistry.validate_accounts()` 已经在校验 `parser_id`，扩展到同一套模式覆盖：
- `reports.yaml` 里每个 section 的 `analyzer_id` 是否在 `PluginRegistry` 里注册过
- `composite_score.weights` 里的 key 是否覆盖了所有已注册的 `analyzer_id`（多了少了都该报错，而不是运行时才发现总分权重对不上）
- `rule_engine` 里 `related_analyzer` 是否指向存在的 analyzer
- `accounts.yaml` 里的 `owner` 是否在一个已知 owner 列表里（为以后多人使用打基础，即使现在只有一个值）

```python
# src/core/doctor.py（骨架）
def run_diagnostics() -> list[str]:
    errors = []
    accounts = load_accounts_config().accounts
    IngestorRegistry.validate_accounts([a.model_dump() for a in accounts])

    known_analyzers = set(PluginRegistry._analyzers.keys())
    reports = load_reports_config()
    for template in reports.report_templates.values():
        for section in template.sections:
            if section.analyzer_id not in known_analyzers | {"analyzer_all"}:
                errors.append(f"未知 analyzer_id: {section.analyzer_id}（章节 {section.id}）")

    weights = load_rules_config().rules.composite_score.weights
    missing = known_analyzers - weights.keys()
    if missing:
        errors.append(f"composite_score.weights 缺少维度: {missing}")

    return errors
```

```bash
minifi doctor   # 改完任意配置文件后跑一遍，改配置的日常习惯
```

### 2.6 建议反馈闭环（action_log）

轻量加一张表，把"操作"维度从"有没有未处理事项"升级成"你上周答应做的事有没有做"：

```sql
CREATE TABLE action_log (
    id INTEGER PRIMARY KEY,
    report_id TEXT NOT NULL,
    suggestion_text TEXT NOT NULL,
    related_analyzer TEXT,
    status TEXT DEFAULT 'open',   -- open | done | dismissed
    created_date TEXT NOT NULL,
    resolved_date TEXT
);
```

下一周的报告里可以直接引用："上周建议 3 项，已完成 1 项，忽略 1 项，1 项仍待处理"——这个反馈会让报告更像"体检"而不是一次性通知。

### 2.7 接入 Alembic 管理数据库迁移

**现状缺口：** `db.py` 里目前只有 `Base.metadata.create_all()`，它只创建不存在的表，不处理已有数据库的 schema 变更。而设计里已经明确规划了"JSON attributes 超过 5 个字段就拆表"的迁移路径——这条路径缺一个真正能执行 `ALTER TABLE` / 数据搬迁的工具。现在接入成本是一次性配置；等真要拆表时才接入，还要面对"用户机器上已经有历史数据"的迁移问题。

**具体改动：**

```bash
pip install alembic
alembic init migrations
```

```ini
# alembic.ini
sqlalchemy.url = sqlite:///data/miniFi.db
```

```python
# migrations/env.py
from src.core.models import Base
target_metadata = Base.metadata
```

建议紧接 Task 2（SQLAlchemy 数据模型）之后加一个 Task 2.5：`alembic revision --autogenerate -m "init schema"`，生成 baseline migration 并 commit，作为以后所有 schema 变更的起点。`db.py` 的 `init_db()` 从"建表"改成"跑 migration"：

```python
# src/core/db.py（调整后）
def init_db(db_path: str = "data/miniFi.db"):
    """初始化数据库：跑 Alembic migration 到最新版本"""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    from alembic.config import Config
    from alembic import command
    alembic_cfg = Config("alembic.ini")
    alembic_cfg.set_main_option("sqlalchemy.url", f"sqlite:///{db_path}")
    command.upgrade(alembic_cfg, "head")
```

CLI 新增：

```bash
minifi db upgrade                          # 相当于 alembic upgrade head
minifi db revision -m "add asset_class"    # 相当于 alembic revision --autogenerate
```

### 2.8 配置文件 Schema 校验（Pydantic）

给三份 YAML 各定义一个模型，加载时校验一遍，字段拼错/类型错/漏填在这一步就能报清楚的错误，而不是运行时才在深处炸掉。`FastAPI` 已经依赖 Pydantic，不需要新增第三方库。

```python
# src/core/config_schema.py
from pydantic import BaseModel, Field, field_validator
from typing import Literal, Optional

class AlertRules(BaseModel):
    balance_below: Optional[float] = None
    balance_critical: Optional[float] = None
    buffer_months: Optional[float] = None

class AccountRules(BaseModel):
    alerts: AlertRules = AlertRules()
    staleness_days: Optional[int] = None

class IngestConfig(BaseModel):
    method: Literal["document", "api", "manual"]
    parser_id: Optional[str] = None
    config: dict = {}

class AccountConfig(BaseModel):
    id: str
    name: str
    institution: str
    country: str
    account_type: Literal["current", "brokerage", "credit_card", "real_estate", "deposit"]
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    domain: str
    role: str
    asset_type: str
    owner: str = "wei"          # 决策 9：owner 字段，默认值即当前唯一用户
    rules: AccountRules = AccountRules()
    ingest: IngestConfig

class AccountsFile(BaseModel):
    accounts: list[AccountConfig]

    @field_validator("accounts")
    @classmethod
    def unique_ids(cls, v):
        ids = [a.id for a in v]
        dupes = {i for i in ids if ids.count(i) > 1}
        if dupes:
            raise ValueError(f"重复的 account id: {dupes}")
        return v
```

`RulesConfig`、`ReportsFile`（含 `ReportSection`、`ReportTemplate`、`CompositeScoreConfig`）按同样套路声明字段即可。加载函数改成校验后再返回：

```python
def load_accounts_config(path=None) -> AccountsFile:
    raw = _load_yaml(path or CONFIG_DIR / "accounts.yaml")
    return AccountsFile(**raw)   # 字段错、类型错、少填必填字段，这里直接抛 ValidationError
```

**附带收益：** 这份模型定义本身就是配置格式的文档——系统设计文档里"章节配置字段"那张手写表格，以后可以直接用模型的字段定义替代，不用两边维护。测试上跟现有 TDD 流程一致，加几个"故意写错的 YAML" fixture，断言抛 `ValidationError`，跟 `test_registry.py` 的写法是同一个模式。

### 2.9 全局设置文件 `config/settings.yaml`

之前 `base_currency` 放在哪里不明确，现在正式确认单独开一个全局设置文件，与账户、规则、报告模板配置分开，装那些"整个系统唯一一份、不属于任何账户/规则/报告"的开关：

```yaml
# config/settings.yaml
base_currency: CNY

# 预留位，未来可能加：
# report_language: zh
# weekly_reminder_day: mon
```

```python
# src/core/config_schema.py 新增
class SettingsConfig(BaseModel):
    base_currency: str = Field(pattern=r"^[A-Z]{3}$")
    report_language: Literal["zh", "en"] = "zh"
```

```python
# src/core/config.py 新增
def load_settings_config(path: str = None) -> SettingsConfig:
    if path is None:
        path = CONFIG_DIR / "settings.yaml"
    return SettingsConfig(**_load_yaml(path))
```

---

## 三、对 Phase 0-1 任务顺序的调整建议

在 Phase 1（数据基础设施）之后、Phase 2（CSV 解析器）之前，插入一个成本很低但能验证核心假设的任务：

**Phase 1.5：手工数据走通端到端闭环**
- 用 Python fixture/dict 手工构造 3-5 个假账户的 `FinancialSnapshot`（含一个 `real_estate` 类型资产），不经过任何真实解析器
- 六个 Analyzer 就算先写最简单的规则实现，跑通 `RuleEngine → 六维度分析 → composite score 聚合 → CLI 输出报告`
- 验证目标：这套六维度框架 + 总分产出的"建议"是否真的有信息量、值得每周看一次

这一步预计 1-2 天能做完，但它验证的是整个产品最大的不确定性（分析框架本身是否有用），值得排在 CSV/PDF/OCR 解析器这些"确定有用但耗时"的基础设施之前。

---

## 小结

这一版改动的共同特点是：**能复用现有字段/表结构的地方，尽量不加新字段**（房产排除、综合分数）；**真正需要新增的地方，都做成配置驱动**（内部转账识别参数、权重、base currency），符合原设计"阈值可调"的产品原则。唯一建议新加的业务表是 `action_log`，用来支撑"建议要有反馈闭环"这个产品层面的补强。

本轮新增的五项（Alembic、Pydantic schema 校验、`minifi doctor` 跨文件校验、全局设置文件、`owner` 字段）都是工程基础设施层面的加固，不改变产品行为，建议尽早并入 Phase 0-1：Alembic 紧跟 Task 2（数据模型）之后引入；Pydantic 校验和 `owner` 字段并入 Task 5（YAML 配置加载）；`minifi doctor` 作为 Task 5/6 之后的收尾任务，一次性把 config schema 校验和跨引用校验都跑起来。这几项做在 Phase 1 越早，后面每加一个 Analyzer/Ingestor/账户时踩坑的概率越低。
