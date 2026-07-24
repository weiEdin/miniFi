# miniFi 前端 UI/UX 设计文档

> 本文档是 miniFi 前端界面的完整设计，基于 2026-07-15 的讨论形成。

## 1. 产品定位

**个人财务体检系统前端界面**。

核心价值：通过 Web UI 提供直观的财务全景视图、健康诊断和数据管理能力。

### 核心功能

1. **Dashboard** - 净资产总览、健康评分、六维健康网格
2. **资产管理** - 按类型分 Tab 查看、账户详情、历史趋势
3. **账户创建** - 分步引导创建新账户
4. **数据导入** - 拖拽上传、手动输入
5. **规则管理** - 规则类型定义、账户规则实例配置
6. **报告查看** - 周报/月报生成和导出

---

## 2. 技术栈

| 层级 | 选型 | 理由 |
|------|------|------|
| 框架 | React 18 + TypeScript | 类型安全，生态成熟 |
| 构建 | Vite | 快速开发体验 |
| 组件 | shadcn/ui + Radix | 无依赖锁定，可定制 |
| 样式 | Tailwind CSS | 实用优先，快速迭代 |
| 图表 | Recharts | React 原生集成 |
| 状态 | Zustand | 轻量简洁 |
| 请求 | TanStack Query | 缓存、乐观更新 |
| 路由 | React Router v6 | 声明式路由 |

---

## 3. 设计风格（Monzo 风格）

### 颜色系统

```
Primary:    #6366F1 (Indigo)
Success:    #22C55E (Green)
Warning:    #F59E0B (Amber)
Danger:     #EF4444 (Red)
Background: #F8FAFC (Slate-50)
Card:       #FFFFFF
Text:       #1E293B (Slate-800)
Muted:      #64748B (Slate-500)
```

### 间距

4px 基础单位 (4, 8, 12, 16, 24, 32, 48)

### 圆角

- 卡片: 8px
- 模态框: 12px
- 胶囊: 9999px

### 阴影

- 卡片: `0 1px 3px rgba(0,0,0,0.1)`
- 悬浮: `0 10px 25px rgba(0,0,0,0.1)`

---

## 4. 页面结构

### 导航结构

```
┌─────────────────────────────────────────────────────────────┐
│  MiniFi Logo                                    [⚙ Settings]│
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  [Dashboard] [现金] [投资] [房产] [负债] [报告] [规则]        │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │                                                     │   │
│  │  Dashboard:                                         │   │
│  │    - 净资产总览                                      │   │
│  │    - 健康评分                                        │   │
│  │    - 六维健康网格                                     │   │
│  │    - 资产分布饼图                                     │   │
│  │    - 需关注事项                                       │   │
│  │                                                     │   │
│  │  资产 Tab (现金/投资/房产/负债):                      │   │
│  │    - Tab 汇总 (总金额、账户数、最后更新)              │   │
│  │    - 账户列表                                        │   │
│  │    - [+ Add Account]                                │   │
│  │                                                     │   │
│  │  账户详情 (点击账户后):                               │   │
│  │    - 账户信息 + 编辑/删除                             │   │
│  │    - 资产列表 + 添加/编辑                             │   │
│  │    - 历史趋势图                                      │   │
│  │    - 导入功能 (拖拽上传 + 手动输入)                   │   │
│  │    - 导入历史                                        │   │
│  │                                                     │   │
│  │  报告:                                               │   │
│  │    - 报告列表                                        │   │
│  │    - 生成/查看/导出                                   │   │
│  │                                                     │   │
│  │  规则:                                               │   │
│  │    - 规则类型管理                                     │   │
│  │    - 规则实例 (Account 关联)                          │   │
│  │                                                     │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 5. 核心页面设计

### 5.1 Dashboard（首页）

**数据源**: `GET /api/dashboard`, `GET /api/health`

**组件**:
- `NetWorthCard` - 净资产大数字 + 货币符号
- `HealthScoreCard` - 健康评分环形图 (0-100)
- `AssetCountCard` - 资产/账户数量统计
- `HealthGrid` - 六维健康卡片网格 (3x2)
- `AssetPieChart` - 资产分布饼图
- `ActionItems` - 需关注事项列表

**六维健康状态**:
| 维度 | 颜色 | 含义 |
|------|------|------|
| 流动性 | 🟢🟡🔴 | 安全/警告/危险 |
| 现金流 | 🟢🟡🔴 | 收支平衡状态 |
| 债务 | 🟢🟡🔴 | 负债健康度 |
| 集中度 | 🟢🟡🔴 | 资产分散程度 |
| 新鲜度 | 🟢🟡🔴 | 数据时效性 |
| 行动 | 🟢🟡🔴 | 待办事项紧迫度 |

### 5.2 资产管理页面（Tab 页）

**数据源**: `GET /api/assets`

**Tab 结构**:
- **现金** - 银行账户、活期、定存
- **投资** - 股票、基金、债券
- **房产** - 不动产估值
- **负债** - 贷款、信用卡

**账户卡片**:
```
┌─────────────────────────────────────────┐
│  🏦 Barclays GBP                        │
├─────────────────────────────────────────┤
│  Balance      £12,345.67               │
│  Last Updated 2026-07-15               │
│  Status       🟢 Healthy               │
├─────────────────────────────────────────┤
│  [View Details]  [Import Data]  [Edit]  │
└─────────────────────────────────────────┘
```

### 5.3 账户详情页面

**点击账户卡片后进入**:

```
┌─────────────────────────────────────────────────────────────┐
│  ← Back to Cash                                             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  🏦 Barclays GBP                                    │   │
│  │  Balance: £12,345.67 | Last Updated: 2026-07-15     │   │
│  │  [Edit Account] [Delete Account]                    │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  资产列表                                           │   │
│  │  ┌─────────────────────────────────────────────────┐ │   │
│  │  │ 💰 Cash                                        │ │   │
│  │  │    Value: £12,345.67 | Updated: 2026-07-15     │ │   │
│  │  │    [Edit Value] [View History]                 │ │   │
│  │  └─────────────────────────────────────────────────┘ │   │
│  │  [+ Add Asset]                                      │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  历史趋势                                           │   │
│  │  ┌─────────────────────────────────────────────────┐ │   │
│  │  │         📈 Balance Trend (30 days)              │ │   │
│  │  │    £12,500 ┤      ╭──────╮                     │ │   │
│  │  │    £12,000 ┤──────╯      ╰──────              │ │   │
│  │  │    £11,500 ┤                                   │ │   │
│  │  │            └─────────────────────              │ │   │
│  │  │              Jul 1    Jul 15                   │ │   │
│  │  └─────────────────────────────────────────────────┘ │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  导入数据                                           │   │
│  │  ┌─────────────────────────────────────────────────┐ │   │
│  │  │  📁 Drag & Drop CSV/PDF here                    │ │   │
│  │  │     or [Browse Files]                           │ │   │
│  │  │  Or [Manual Entry]                              │ │   │
│  │  └─────────────────────────────────────────────────┘ │   │
│  │                                                     │   │
│  │  导入历史                                           │   │
│  │  ┌─────────────────────────────────────────────────┐ │   │
│  │  │ 2026-07-15 | statement.csv | 12 records | ✅    │ │   │
│  │  │ 2026-07-01 | june.csv      | 8 records  | ✅    │ │   │
│  │  └─────────────────────────────────────────────────┘ │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 5.4 账户创建页面（分步引导）

**Step 1: 选择账户类型**
```
┌─────────────────────────────────────────┐
│  Select Account Type                    │
├─────────────────────────────────────────┤
│  ┌─────────┐  ┌─────────┐  ┌─────────┐ │
│  │  💳     │  │  🏦     │  │  📈     │ │
│  │ Current │  │ Savings │  │Investment│ │
│  └─────────┘  └─────────┘  └─────────┘ │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐ │
│  │  🏠     │  │  💳     │  │  ➕     │ │
│  │Property │  │ Credit  │  │ Custom  │ │
│  └─────────┘  └─────────┘  └─────────┘ │
└─────────────────────────────────────────┘
```

**Step 2: 基本信息**
```
┌─────────────────────────────────────────┐
│  Account Information                    │
├─────────────────────────────────────────┤
│  Name:        [Barclays Current    ]    │
│  Institution: [Barclays            ]    │
│  Country:     [UK               ▼]      │
│  Currency:    [GBP              ▼]      │
│  Domain:      [UK Operations     ▼]     │
│  Role:        [Payment Hub       ▼]     │
└─────────────────────────────────────────┘
```

**Step 3: 告警规则**
```
┌─────────────────────────────────────────┐
│  Alert Rules                            │
├─────────────────────────────────────────┤
│  Balance Below:    [£300           ]    │
│  Balance Critical: [£100           ]    │
│  Staleness Days:   [7              ]    │
└─────────────────────────────────────────┘
```

**Step 4: 导入配置**
```
┌─────────────────────────────────────────┐
│  Import Configuration                   │
├─────────────────────────────────────────┤
│  Method:  (○) Document  (○) API  (○) Manual│
│  Parser:  [CSV Generic           ▼]     │
│  Config:  [{}]                          │
└─────────────────────────────────────────┘
```

**Step 5: 添加资产**
```
┌─────────────────────────────────────────┐
│  Add Assets                             │
├─────────────────────────────────────────┤
│  [+ Add Asset]                          │
│                                         │
│  ┌─────────────────────────────────────┐│
│  │ Name: [Cash           ]            ││
│  │ Type: [cash           ▼]           ││
│  │ Value: [12345.67      ]            ││
│  │ Currency: [GBP        ▼]           ││
│  └─────────────────────────────────────┘│
│                                         │
│  [+ Add Another Asset]                  │
└─────────────────────────────────────────┘
```

### 5.5 规则管理页面

**概念模型**:
```
Rule Type (规则类型)
    │
    ├── balance_below (余额低于阈值)
    ├── balance_critical (余额危险阈值)
    ├── staleness_days (数据新鲜度)
    ├── liquidity_months (流动性月数)
    └── ...

Rule Instance (规则实例 - 关联到 Account)
    │
    ├── acct_barclays → balance_below = £300
    ├── acct_barclays → staleness_days = 7
    ├── acct_chase → balance_below = £500
    └── ...
```

**页面布局**:
```
┌─────────────────────────────────────────────────────────────┐
│  Rules Management                                           │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Rule Types                                         │   │
│  │  ┌─────────────────────────────────────────────────┐ │   │
│  │  │ 📋 balance_below                               │ │   │
│  │  │    Type: threshold | Unit: currency             │ │   │
│  │  │    Default: 300 | Scope: account                │ │   │
│  │  │    [Edit] [Delete]                              │ │   │
│  │  └─────────────────────────────────────────────────┘ │   │
│  │  ┌─────────────────────────────────────────────────┐ │   │
│  │  │ 📋 staleness_days                              │ │   │
│  │  │    Type: staleness | Unit: days                 │ │   │
│  │  │    Default: 7 | Scope: global                   │ │   │
│  │  │    [Edit] [Delete]                              │ │   │
│  │  └─────────────────────────────────────────────────┘ │   │
│  │                                                     │   │
│  │  [+ Add Rule Type]                                  │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Rule Instances (Account Associations)              │   │
│  │  ┌─────────────────────────────────────────────────┐ │   │
│  │  │ 🏦 acct_barclays                               │ │   │
│  │  │    ├── balance_below: £300                     │ │   │
│  │  │    ├── balance_critical: £100                  │ │   │
│  │  │    └── staleness_days: 7                       │ │   │
│  │  │    [Edit Rules]                                │ │   │
│  │  └─────────────────────────────────────────────────┘ │   │
│  │  ┌─────────────────────────────────────────────────┐ │   │
│  │  │ 🏦 acct_chase                                  │ │   │
│  │  │    ├── balance_below: £500                     │ │   │
│  │  │    └── staleness_days: 14                      │ │   │
│  │  │    [Edit Rules]                                │ │   │
│  │  └─────────────────────────────────────────────────┘ │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 5.6 导入页面

**导入方式**:
- 拖拽上传 CSV/PDF
- 选择目标账户
- 预览解析结果
- 确认导入

**手动输入**:
```
┌─────────────────────────────────────────┐
│  Manual Entry                           │
├─────────────────────────────────────────┤
│  Account:   [Barclays GBP      ▼]      │
│  Asset:     [Cash              ▼]      │
│  Value:     [12345.67          ]       │
│  Date:      [2026-07-15        ]       │
│  Source:    [Manual                   ] │
│  Notes:     [                          ]│
│                                         │
│  [Save Entry]                           │
└─────────────────────────────────────────┘
```

### 5.7 报告页面

**报告列表**:
```
┌─────────────────────────────────────────┐
│  Reports                                │
├─────────────────────────────────────────┤
│  ┌─────────────────────────────────────┐│
│  │ 📊 Weekly Health Check             ││
│  │ Last: 2026-07-15  Status: Ready    ││
│  │ [View] [Generate] [Export PDF]      ││
│  └─────────────────────────────────────┘│
│  ┌─────────────────────────────────────┐│
│  │ 📊 Monthly CFO Report              ││
│  │ Last: 2026-06-30  Status: Ready    ││
│  │ [View] [Generate] [Export PDF]      ││
│  └─────────────────────────────────────┘│
└─────────────────────────────────────────┘
```

---

## 6. 后端 Rule 系统重构

### 6.1 当前状态

Rule 系统目前是纯 YAML 文件驱动，没有数据库表，API 只有内存缓存：

| 组件 | 状态 |
|------|------|
| `rule_types` 表 | ❌ 不存在 |
| `rule_instances` 表 | ❌ 不存在 |
| RuleEngine 类 | ✅ 存在但未使用 |
| Analyzers 使用规则 | ❌ 硬编码阈值 |
| API Rule CRUD | ❌ 只有内存缓存 |
| Write Layer | ❌ 无规则相关方法 |

### 6.2 目标模型

**配置驱动，不入库，保留两层逻辑结构**:

```
config/rules.yaml (Rule Types - 全局定义)
├── balance_below: {type: threshold, unit: currency, default: 300, ...}
├── staleness_days: {type: staleness, unit: days, default: 7, ...}
└── ...

config/accounts.yaml (Rule Instances - 账户覆盖)
├── acct_barclays:
│   └── rules:
│       ├── balance_below: 500  ← 覆盖默认值
│       └── staleness_days: 7
└── acct_chase:
    └── rules:
        └── balance_below: 1000
```

### 6.3 需要的后端改动

| 组件 | 改动 | 说明 |
|------|------|------|
| `RuleEngine` | **增强** | 从 DB 加载改为从 YAML 加载，支持账户覆盖 |
| `WriteLayer` | **新增方法** | `write_rule_type()`, `write_rule_instance()` 写入 YAML |
| `Analyzers` | **修改** | 从硬编码改为从 RuleEngine 读取阈值 |
| `API Rules` | **增强** | PUT 持久化到 YAML 而非内存缓存 |
| `SnapshotBuilder` | **修改** | 传递 RuleEngine 到 Snapshot |

### 6.4 RuleEngine 改造

```python
class RuleEngine:
    def load_from_config(self):
        """从 YAML 配置加载规则"""
        # 1. 加载 rules.yaml → rule_types (全局定义)
        # 2. 加载 accounts.yaml → rule_instances (账户覆盖)
        # 3. 合并：账户值覆盖默认值
    
    def get(self, rule_id: str, account_id: str | None = None) -> float:
        """获取规则值"""
        # 1. 检查 account_id 对应的覆盖值
        # 2. 回退到 rules.yaml 默认值
        # 3. 回退到代码硬编码默认值
    
    def get_analyzer_rules(self, analyzer_id: str, account_id: str | None = None) -> dict:
        """获取分析器相关规则"""
        # 过滤 related_analyzer == analyzer_id
```

### 6.5 Write Layer 扩展

```python
class WriteLayer:
    @staticmethod
    def write_rule_type(rule_id: str, data: dict) -> str:
        """创建或更新规则类型 → 写入 rules.yaml"""
        # 读取 rules.yaml
        # 更新 dimensions 部分
        # 写回文件
    
    @staticmethod
    def write_rule_instance(account_id: str, rule_id: str, value: float) -> str:
        """创建或更新规则实例 → 写入 accounts.yaml"""
        # 读取 accounts.yaml
        # 找到对应 account
        # 更新 rules 部分
        # 写回文件
    
    @staticmethod
    def delete_rule_instance(account_id: str, rule_id: str) -> bool:
        """删除规则实例 → 从 accounts.yaml 移除"""
        # 读取 accounts.yaml
        # 找到对应 account
        # 删除 rules 中的 rule_id
        # 写回文件
```

### 6.6 API 端点

| 端点 | 方法 | 用途 |
|------|------|------|
| `/api/rule-types` | GET | 获取所有规则类型 |
| `/api/rule-types` | POST | 创建规则类型 → 写 YAML |
| `/api/rule-types/{id}` | PUT | 更新规则类型 → 写 YAML |
| `/api/rule-types/{id}` | DELETE | 删除规则类型 → 写 YAML |
| `/api/rule-instances` | GET | 获取所有规则实例 |
| `/api/rule-instances?account_id={id}` | GET | 获取账户的规则实例 |
| `/api/rule-instances` | POST | 创建规则实例 → 写 YAML |
| `/api/rule-instances/{id}` | PUT | 更新规则实例 → 写 YAML |
| `/api/rule-instances/{id}` | DELETE | 删除规则实例 → 写 YAML |
| `/api/accounts/{id}/rules` | GET | 获取账户关联的规则 |
| `/api/accounts/{id}/rules` | PUT | 批量更新账户规则 |

### 6.7 Analyzers 集成

```python
class LiquidityAnalyzer(AnalyzerBase):
    def analyze(self, snapshot: FinancialSnapshot) -> HealthDimension:
        # 从 snapshot 获取 rule_engine
        green_months = snapshot.rule_engine.get("green_months")
        yellow_months = snapshot.rule_engine.get("yellow_months")
        
        # 使用动态阈值
        if months >= green_months:
            status = "green"
        elif months >= yellow_months:
            status = "yellow"
        else:
            status = "red"
```

---

## 7. API 集成

### 7.1 现有端点

| 端点 | 方法 | 用途 | 状态 |
|------|------|------|------|
| `/api/dashboard` | GET | 仪表盘数据 | ✅ 已有 |
| `/api/health` | GET | 健康详情 | ✅ 已有 |
| `/api/assets` | GET | 资产列表 | ✅ 已有 |
| `/api/reports` | GET | 报告列表 | ✅ 已有 |
| `/api/import` | POST | 数据导入 | ✅ 已有 |
| `/api/rules` | GET | 规则列表 | ✅ 已有 |
| `/api/rules/{id}` | PUT | 更新规则 | ✅ 已有 |

### 7.2 需要新增的端点

| 端点 | 方法 | 用途 |
|------|------|------|
| `/api/accounts` | GET | 获取所有账户 |
| `/api/accounts` | POST | 创建账户 |
| `/api/accounts/{id}` | GET | 获取账户详情 |
| `/api/accounts/{id}` | PUT | 更新账户 |
| `/api/accounts/{id}` | DELETE | 删除账户 |
| `/api/accounts/{id}/assets` | GET | 获取账户资产列表 |
| `/api/accounts/{id}/snapshots` | GET | 获取账户历史数据 |
| `/api/accounts/{id}/imports` | GET | 获取导入历史 |
| `/api/accounts/{id}/rules` | GET | 获取账户关联的规则 |
| `/api/accounts/{id}/rules` | PUT | 更新账户关联的规则 |
| `/api/assets` | POST | 创建资产 |
| `/api/assets/{id}` | PUT | 更新资产 |
| `/api/assets/{id}` | DELETE | 删除资产 |
| `/api/upload` | POST | 文件上传 |

---

## 8. 组件树

```
web/src/
├── components/
│   ├── ui/                    # shadcn/ui 基础组件
│   │   ├── button.tsx
│   │   ├── card.tsx
│   │   ├── badge.tsx
│   │   ├── dialog.tsx
│   │   ├── form.tsx
│   │   ├── input.tsx
│   │   ├── select.tsx
│   │   ├── tabs.tsx
│   │   └── ...
│   ├── dashboard/
│   │   ├── NetWorthCard.tsx
│   │   ├── HealthScoreCard.tsx
│   │   ├── HealthGrid.tsx
│   │   ├── AssetPieChart.tsx
│   │   └── ActionItems.tsx
│   ├── assets/
│   │   ├── AccountCard.tsx
│   │   ├── AccountList.tsx
│   │   ├── AccountDetail.tsx
│   │   ├── AddAccountWizard.tsx
│   │   ├── AddAssetDialog.tsx
│   │   └── EditAssetDialog.tsx
│   ├── import/
│   │   ├── FileUpload.tsx
│   │   ├── ImportPreview.tsx
│   │   ├── ImportHistory.tsx
│   │   └── ManualEntry.tsx
│   ├── reports/
│   │   ├── ReportList.tsx
│   │   └── ReportView.tsx
│   ├── rules/
│   │   ├── RuleTypeList.tsx
│   │   ├── RuleTypeForm.tsx
│   │   ├── RuleInstanceList.tsx
│   │   └── RuleInstanceForm.tsx
│   └── layout/
│       ├── Header.tsx
│       ├── Sidebar.tsx
│       ├── TabNav.tsx
│       └── PageContainer.tsx
├── hooks/
│   ├── useDashboard.ts
│   ├── useAssets.ts
│   ├── useAccounts.ts
│   ├── useImport.ts
│   ├── useRules.ts
│   └── useRuleInstances.ts
├── stores/
│   └── appStore.ts
├── lib/
│   ├── api.ts
│   └── utils.ts
├── pages/
│   ├── Dashboard.tsx
│   ├── Assets.tsx
│   ├── AccountDetail.tsx
│   ├── Import.tsx
│   ├── Reports.tsx
│   └── Settings.tsx
├── App.tsx
└── main.tsx
```

---

## 9. 响应式设计

| 断点 | 布局 |
|------|------|
| `< 768px` | 单列，卡片堆叠 |
| `768-1024px` | 双列网格 |
| `> 1024px` | 三列网格，侧边栏可选 |

---

## 10. 交互细节

1. **健康卡片悬浮**: 显示详细解释和建议
2. **账户卡片展开**: 点击显示余额趋势图
3. **导入拖拽**: 支持拖拽上传，实时预览
4. **数据刷新**: TanStack Query 自动缓存，支持手动刷新
5. **骨架屏**: 加载状态显示骨架屏
6. **分步引导**: 账户创建使用 Wizard 组件，支持前进/后退
7. **表单验证**: 实时验证，提交前校验

---

## 11. 开发阶段

| 阶段 | 任务 | 预估 |
|------|------|------|
| **Phase 1** | RuleEngine 从 YAML 加载 | 0.5天 |
| **Phase 2** | WriteLayer 扩展（YAML 读写） | 0.5天 |
| **Phase 3** | API 端点（持久化到 YAML） | 1天 |
| **Phase 4** | Analyzers 集成 | 0.5天 |
| **Phase 5** | 前端项目脚手架 | 1天 |
| **Phase 6** | Dashboard 页面 | 2天 |
| **Phase 7** | 资产管理 + 账户详情 | 3天 |
| **Phase 8** | 规则管理页面 | 2天 |
| **Phase 9** | 数据导入 | 1天 |
| **Phase 10** | 报告 + 设置 | 1天 |
| **Phase 11** | 响应式 + 优化 | 1天 |

**总计**: 约 13.5 天

---

## 12. 数据流

```
┌─────────────────────────────────────────────────────────────┐
│                      前端 UI                                │
├─────────────────────────────────────────────────────────────┤
│  Dashboard ──────► GET /api/dashboard                       │
│                ──► GET /api/health                          │
│                                                             │
│  资产 Tab ────────► GET /api/assets?domain={domain}         │
│                                                             │
│  账户详情 ────────► GET /api/accounts/{id}                  │
│                ──► GET /api/accounts/{id}/assets            │
│                ──► GET /api/accounts/{id}/snapshots         │
│                ──► GET /api/accounts/{id}/imports           │
│                                                             │
│  导入 ───────────► POST /api/upload (multipart)             │
│                ──► POST /api/import                         │
│                ──► POST /api/assets (手动输入)               │
│                                                             │
│  规则 ───────────► GET /api/rule-types                      │
│                ──► POST /api/rule-types                     │
│                ──► PUT /api/rule-types/{id}                 │
│                ──► GET /api/rule-instances                  │
│                ──► POST /api/rule-instances                 │
│                ──► PUT /api/rule-instances/{id}             │
│                ──► GET /api/accounts/{id}/rules             │
│                ──► PUT /api/accounts/{id}/rules             │
└─────────────────────────────────────────────────────────────┘
```

---

## 13. 附录

### 13.1 账户类型枚举

```python
class AccountType(str, Enum):
    current = "current"           # 活期账户
    savings = "savings"           # 储蓄账户
    brokerage = "brokerage"       # 券商账户
    credit_card = "credit_card"   # 信用卡
    investment = "investment"     # 投资账户
    deposit = "deposit"           # 定存
    property = "property"         # 房产
```

### 13.2 资产类型枚举

```python
class AssetType(str, Enum):
    cash = "cash"                 # 现金
    stock = "stock"               # 股票
    fund = "fund"                 # 基金
    bond = "bond"                 # 债券
    property = "property"         # 房产
    deposit = "deposit"           # 定存
    other = "other"               # 其他
```

### 13.3 域枚举

```python
class Domain(str, Enum):
    UK_OPERATIONS = "UK_OPERATIONS"
    CHINA_LIVING = "CHINA_LIVING"
    UK_INVESTMENTS = "UK_INVESTMENTS"
    GLOBAL_SAVINGS = "GLOBAL_SAVINGS"
```

### 13.4 角色枚举

```python
class AccountRole(str, Enum):
    PAYMENT_HUB = "PAYMENT_HUB"
    LIVING_RESERVE = "LIVING_RESERVE"
    LIQUIDITY_BUFFER = "LIQUIDITY_BUFFER"
    INVESTMENT_VEHICLE = "INVESTMENT_VEHICLE"
    INVESTMENT_PROPERTY = "INVESTMENT_PROPERTY"
```
