# 人机共读项目知识库（Human-Agent Knowledge Base）

本仓库采用**三层金字塔知识架构**，让新加入的人类工程师与各类 AI 编程智能体（Google Antigravity、Claude Code、Codex、Cursor 等）共享同一套随 Git 分支原子演进的事实源，同时彻底根治根规则文件（`GEMINI.md` / `AGENTS.md`）随时间膨胀的问题。

```mermaid
flowchart TD
    L1["第 1 层：薄路由层 (GEMINI.md -> AGENTS.md, < 100 行)<br/>全局铁律 + 普通 Markdown 链接按需指路"]
    L2A["第 2 层 A：静态架构与领域知识库 (docs/)<br/>系统拓扑 · 认证状态机 · 领域不变量 · ADR · 代码排障"]
    L2B["第 2 层 B：运行手册与演进脉络 (context/)<br/>Worktree 流程 · 本地/生产运维 · 质量门禁 · 证据追踪"]
    L3["第 3 层：按需可执行技能包 (.agents/skills/)<br/>YAML 索引渐进式披露 · 多步标准 SOP · 自检脚本"]

    L1 -->|"按需 read_file"| L2A
    L1 -->|"按需 read_file"| L2B
    L1 -->|"命中任务描述时激活"| L3
    L3 -->|"执行中参考约束"| L2A
    L3 -->|"执行中调用命令"| L2B
```

## 1. 目录结构与职责边界

为什么将知识拆分为 `docs/`、`context/` 与 `.agents/skills/`？

| 层级与目录 | 回答的核心问题 | 加载时机 | 归档内容边界 |
| --- | --- | --- | --- |
| [`AGENTS.md`](../AGENTS.md)（`GEMINI.md` 软链指向它） | 进门必守的红线是什么？去哪里找深层资料？ | **常驻上下文**（严格 < 100 行） | 全局开发主流程、4 条以内不可违背的代码红线、指向下层文档的普通 Markdown 链接表。 |
| `docs/architecture/` | 系统怎么分层？请求、鉴权与跨端代码生成怎么流转？ | **按需读取** | 全栈拓扑、OpenAPI 客户端生成链路、邮件编译链路、JWT 状态机与权限边界（配 Mermaid 图）。 |
| `docs/domain/` | 核心数据模型怎么分层？有哪些业务与数据不变量？ | **按需读取** | SQLModel Schema 命名约定、主键/时间/级联删除不变量，以及下游业务项目的领域词典扩展槽。 |
| `docs/adr/` | 当年为什么做这个技术取舍？重构时什么不能随便改？ | **按需读取** | 架构决策记录（ADR），防止后续维护者或 AI 好心办坏事把刻意设计的防坑机制「优化」掉。 |
| `docs/troubleshooting/` | 遇到典型编译、契约漂移或门禁报错怎么秒级定位？ | **按需读取** | 代码契约、配置校验、AST 查重、工作树软链等代码与工具链共性排障手册。 |
| [`context/`](../context/README.md) | 本地环境怎么起？分支怎么合？某次线上/CI 行为变化依据是什么？ | **按需读取** | 运维手册、Worktree 与质量门禁流程，以及按 [`context/maintenance.md`](../context/maintenance.md) 维护的证据链问答与变更日志。 |
| [`.agents/skills/`](../.agents/skills/) | 某个多步研发任务具体按哪 1-2-3 步执行和验收？ | **渐进式披露**（平时仅加载 YAML 摘要） | 全栈功能切片 SOP、知识库归档与瘦身 SOP、第三方库内置技能管理。 |

## 2. 本目录索引

- **架构设计（`architecture/`）**
  - [全栈系统拓扑与跨端契约链路](architecture/overview.md)
  - [认证状态机、密码安全与权限矩阵](architecture/auth-and-permissions.md)
- **领域模型（`domain/`）**
  - [领域词典、数据不变量与下游业务扩展槽](domain/glossary-and-invariants.md)
- **架构决策记录（`adr/`）**
  - [ADR 索引与编写规范](adr/README.md)
  - [ADR-001：OpenAPI 强类型客户端与邮件模板生成产物管控](adr/001-openapi-codegen-and-generated-artifacts.md)
  - [ADR-002：隔离容器测试栈与 AST 结构化复用门禁](adr/002-isolated-testing-and-structural-reuse-guards.md)
  - [ADR-003：三层人机共读知识库与上下文预算治理](adr/003-three-layer-human-agent-knowledge-base.md)
- **排障档案（`troubleshooting/`）**
  - [排障检索入口](troubleshooting/README.md)
  - [代码契约与工具链高频踩坑速查](troubleshooting/common-pitfalls.md)

## 3. 知识库零腐烂维护闭环

1. **用 `/learn` 定向归档，拒绝无脑堆砌根文件**
   - 排完代码/工具链共性坑：归档至 `docs/troubleshooting/`；
   - 遇到环境或 CI 触发条件演进：按 [`context/maintenance.md`](../context/maintenance.md) 归档至 `context/questions/`；
   - 沉淀固定多步操作流：封装为 `.agents/skills/<skill-name>/SKILL.md`；
   - 仅当新增全仓通用的致命红线或顶层新主题入口时，才更新 `AGENTS.md`。
2. **代码与文档同分支原子提交**
   - 修改数据模型、认证权限、跨端生成脚本或部署拓扑的 PR，必须在同一分支内同步更新对应的 `docs/` 或 `context/` 页面。
3. **自动化健康巡检**
   - 随时运行知识库巡检脚本，校验 `GEMINI.md` 软链一致性、`AGENTS.md` 行数/字节预算、是否误用 `@[...]` 强制内联语法，以及全仓知识库 Markdown 相对链接是否全部有效：
     ```bash
     uv run python .agents/skills/knowledge-base-curator/scripts/check_kb_health.py
     ```

## 4. 基于本 Starter 孵化新业务项目时的初始化清单

使用本模板创建下游业务仓库后，建议在首个任务分支完成以下 3 项定制：

1. 在 [`docs/domain/glossary-and-invariants.md`](domain/glossary-and-invariants.md) 的「下游业务领域扩展区」填入你的核心业务实体、行业术语口径与精度/状态不变量（例如金融净值 `Decimal` 精度规则、物联网设备状态周期等）。
2. 若下游项目新增了独立子系统（例如新增 `worker/` 或 `quant/` 目录），可在该子目录下放置仅几十行的子目录级 `GEMINI.md`（按目录树就近生效，不污染其他模块上下文）。
3. 保留 `check_kb_health.py` 并在新增业务 Skill 或 ADR 后运行验证。
