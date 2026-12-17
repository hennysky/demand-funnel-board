# 需求漏斗看板 (Demand Funnel Board) · v1.1.0

<p align="center">
  <img src="https://img.shields.io/badge/version-v1.1.0-blue.svg" alt="Version 1.1.0">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License MIT">
  <img src="https://img.shields.io/badge/runtime-Zero%20Build-brightgreen.svg" alt="Zero Build">
  <img src="https://img.shields.io/badge/theme-Dark%20%2F%20Light-purple.svg" alt="Dark / Light Theme">
  <img src="https://img.shields.io/badge/PRs-Welcome-orange.svg" alt="PRs Welcome">
</p>

<p align="center">
  <strong>面向敏捷产研、数字化运营与技术团队的轻量级全生命周期需求管理看板。</strong><br>
  四阶漏斗 · 日历时间轴 · 协同待办 · 技术待办 · 本地优先 · 可选云端共享
</p>

---

## 目录

- [项目亮点](#项目亮点)
- [界面预览](#界面预览)
- [快速开始](#快速开始)
- [数据结构](#数据结构)
- [云端共享（可选）](#云端共享可选)
- [数据采集集成（可选）](#数据采集集成可选)
- [数据安全与脱敏](#数据安全与脱敏)
- [目录结构](#目录结构)
- [版本记录](#版本记录)
- [开源协议](#开源协议)

## 项目亮点

### 1. 四阶需求全生命周期漏斗

- 标准四列：`新收到 / 待沟通`、`推进中`、`遇到卡点 / 待协调`、`已完成 / 已上线`。
- 指标概览：需求总量、推进中、卡点事项、超 14 天未更新、已完成、待办完成情况。
- 支持卡片展开 / 收起、全部展开、拖拽变更状态、来源渠道筛选与精准搜索。
- 卡片保留原始沟通背景、卡点说明和推进记录，长文本自动换行。

### 2. 日历横向时间轴

- 横向日历刻度与需求进度条，支持鼠标拖拽、滚轮和触控板滑动。
- 左侧事项列冻结，横向滚动时保持上下文。
- 一键定位今天，停滞与卡点状态直观标识。

### 3. 协同待办与技术待办

- 待办支持分类筛选、勾选完成、即时统计和转为正式需求。
- 可扫描代码仓库中的 `TODO` / `FIXME` 标记，集中展示技术债务。

### 4. 更完整的操作反馈

- 自定义日期选择器，支持月份切换与“今天”快捷选择。
- 正式确认弹窗替代浏览器默认提示。
- 轻提示即时反馈保存、复制、导入导出等操作结果。

### 5. 本地优先，可选云端共享

- 默认直接使用内嵌脱敏数据，双击 `index.html` 即可运行。
- 浏览器本地保存主题、待办完成状态、手工新增与待同步变更。
- 配置云数据库后，多人读取同一份数据，页面修改自动同步。
- 自动采集脚本可通过 `user_edited` 保护页面手工编辑，避免旧数据覆盖。

### 6. 零构建依赖

- 原生 HTML5 / CSS3 / ES6+，无需 Node.js、npm 或打包工具。
- Python 生成器仅使用标准库。
- 可部署到 GitHub Pages、Vercel、Cloudflare Pages、Nginx 或直接本地打开。

## 界面预览

### 1. 需求漏斗看板

![看板分列预览](assets/kanban-preview.png)

### 2. 日历时间轴

![时间轴预览](assets/timeline-preview.png)

### 3. 协同待办清单

![待办清单预览](assets/todos-preview.png)

## 快速开始

### 直接打开

```bash
git clone https://github.com/hennysky/demand-funnel-board.git
cd demand-funnel-board
open index.html   # macOS；Windows 可直接双击 index.html
```

### 修改演示数据

编辑 `data/sample-data.json`，然后重新生成页面内嵌数据：

```bash
python3 scripts/generate.py
```

也可以指定自己的数据文件：

```bash
python3 scripts/generate.py --data /path/to/my-data.json
```

扫描当前仓库的代码待办：

```bash
python3 scripts/generate.py --scan-code
```

生成器只替换 `index.html` 中的 `board-data` JSON 块，不修改页面样式和交互代码。

## 数据结构

页面内嵌数据块：

```html
<script type="application/json" id="board-data">
{
  "generatedAt": "2026-12-17 16:50",
  "requirements": [],
  "todos": [],
  "codeTodos": []
}
</script>
```

### `requirements`

| 字段 | 说明 |
| --- | --- |
| `id` | 唯一标识 |
| `title` | 需求标题 |
| `source` | 提出人或来源 |
| `channel` | `chat` / `dingtalk_chat` / `dingtalk_todo` / `project_task` / `ticket` / `manual` / `agent_chat` |
| `date` | 提出日期，`YYYY-MM-DD` |
| `status` | `todo` / `doing` / `blocked` / `done` |
| `updated` | 最后更新日期 |
| `quote` | 原始沟通背景或需求描述 |
| `blocker` | 卡点原因 |
| `notes` | 推进记录或备注 |

### `todos`

| 字段 | 说明 |
| --- | --- |
| `id` | 唯一标识 |
| `subject` | 待办内容 |
| `creator` | 归属人或分类 |
| `dept` | 部门 / 分类 |
| `date` | 记录日期 |
| `status` | `todo` / `done` |
| `channel` | 可选，来源渠道 |

### `codeTodos`

| 字段 | 说明 |
| --- | --- |
| `file` | 文件路径 |
| `line` | 行号 |
| `tag` | `TODO` / `FIXME` |
| `text` | 待办说明 |

## 云端共享（可选）

公开版默认不连接任何云数据库，也不会加载云端 SDK。若需要多人共享，可自行创建兼容表，并在 `index.html` 的 `board-data` 脚本之前注入配置；配置后 SDK 才会按需加载：

```html
<script>
  window.FUNNEL_BOARD_CONFIG = {
    endpoint: "https://your-app.example.com",
    publishableKey: "your-publishable-key",
    table: "funnel_items"
  };
</script>
```

> 请使用前端可发布的 publishable key，不要填入服务端私钥。生产环境必须同时配置数据库行级权限（RLS）和表级访问权限。

建议表结构：

```sql
create table funnel_items (
  item_id text primary key,
  kind text not null check (kind in ('requirement', 'todo')),
  payload jsonb not null,
  user_edited boolean not null default false,
  updated_at timestamptz not null default now()
);
```

前端行为：

- 启动时先用内嵌数据渲染，再异步读取云端数据。
- 只写实际变更的条目，不把整个看板标记为人工编辑。
- 页面手工修改会设置 `user_edited = true`。
- 删除仅限用户明确点击删除的特定条目，不用本地旧列表反向删除云端数据。
- 云端不可用时退回本地模式，未同步变更保留在浏览器本地。

自动采集端建议使用带 `user_edited` 保护的 upsert：

```sql
insert into funnel_items (item_id, kind, payload)
select x->>'item_id', x->>'kind', x->'payload'
from jsonb_array_elements($1::jsonb) as x
on conflict (item_id) do update
set payload = case when funnel_items.user_edited then funnel_items.payload else excluded.payload end,
    updated_at = now();
```

## 数据采集集成（可选）

`scripts/integrations/` 提供两个按需运行的参考脚本：

- `fetch_todos.py`：通过本机已授权的 `dws` CLI 拉取钉钉待办全量，包含创建人、执行人、参与人三种角色。
- `scan_agent_tasks.py`：扫描本机 Codex、Claude Code、WorkBuddy 会话，输出近期需求信号候选。

```bash
# 拉取钉钉待办到 sources/dingtalk.json（sources/ 已被 Git 忽略）
python3 scripts/integrations/fetch_todos.py

# 扫描近 2 天 Agent 会话候选
python3 scripts/integrations/scan_agent_tasks.py --days 2
```

这些脚本只负责生成候选或原始数据，不应把结果直接公开。入库前仍需人工判断，并先做敏感信息检查。

## 数据安全与脱敏

- 公开仓库默认只包含完全虚构的示例数据。
- 不包含真实企业内部人员姓名、聊天原文、业务数据、生产应用地址或密钥。
- `.gitignore` 默认忽略 `sources/`、`private/`、`*.local.json`、`.env*`、备份文件和发布标记。
- `index.html` 会内嵌生成后的数据；使用真实数据生成后，请勿将生成后的页面提交到公开仓库。
- 建议提交前搜索姓名、内部系统名、域名、令牌、密钥和聊天原文。

## 目录结构

```text
demand-funnel-board/
├── assets/                       # 界面预览截图
├── data/
│   └── sample-data.json          # 完全脱敏的演示数据
├── scripts/
│   ├── generate.py               # 零依赖数据生成与代码扫描
│   └── integrations/
│       ├── fetch_todos.py        # 可选：钉钉待办采集
│       └── scan_agent_tasks.py   # 可选：Agent 会话候选扫描
├── index.html                    # 核心看板页面
├── CHANGELOG.md                  # 版本变更记录
├── LICENSE                       # MIT
├── .gitignore                    # 敏感数据防泄漏规则
└── README.md
```

## 版本记录

- **v1.1.0**（2026-12-17）：回流通用交互、云端共享、手工编辑保护、待办与 Agent 候选采集能力，默认本地脱敏运行。
- **v1.0.0**（2026-10-23）：首个开源版本，包含四阶漏斗、时间轴、协同待办、技术债务扫描与双主题。

详见 [CHANGELOG.md](CHANGELOG.md)。

## 开源协议

本项目采用 [MIT License](LICENSE) 授权，允许自由使用、修改、集成与商业化。欢迎提交 Issue 和 Pull Request。
