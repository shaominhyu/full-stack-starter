# 架构决策记录（ADR）

本目录记录影响全仓工程边界、工具链约束或核心技术选型的关键决策（Architecture Decision Records）。

**核心目的**：向后续接手的人类开发者与 AI 智能体解释**「为什么当前代码要这样设计」**，防止在后续重构中因不了解历史背景而把刻意的保护机制当作冗余代码「优化」掉。

## 当前有效决策索引

| 编号 | 标题 | 状态 | 关键约束对象 |
| --- | --- | --- | --- |
| [ADR-001](001-openapi-codegen-and-generated-artifacts.md) | OpenAPI 强类型客户端与邮件模板生成产物管控 | Accepted | `frontend/src/client/`、`backend/app/email-templates/`、`scripts/generate-client.sh` |
| [ADR-002](002-isolated-testing-and-structural-reuse-guards.md) | 隔离容器测试栈与 AST 结构化复用门禁 | Accepted | `scripts/test-isolated.sh`、`scripts/check-duplication.sh`、`.ast-grep/` |
| [ADR-003](003-three-layer-human-agent-knowledge-base.md) | 三层人机共读知识库与上下文预算治理 | Accepted | `AGENTS.md`、`GEMINI.md`、`docs/`、`context/`、`.agents/skills/` |

## 何时新增或修订 ADR

1. 引入新的基础设施依赖、鉴权机制、跨端通信协议或全局代码门禁时，按 `NNN-kebab-title.md` 新增一篇精简 ADR。
2. 当旧决策被新架构推翻时，**不要直接删除旧文件**：将旧 ADR 状态改为 `Superseded by ADR-XXX`，并在新 ADR 中说明推翻原因与迁移边界。

## 精简模板

```markdown
# ADR-NNN：<决策标题>

- **状态**：Accepted | Superseded by ADR-XXX
- **日期**：YYYY-MM-DD

## 背景与问题
<促成该决策的真实工程痛点或风险。>

## 决策内容
<我们决定采用的具体方案与硬性约束。>

## 影响与取舍
<带来的收益、引入的维护成本，以及严禁违背的边界。>
```
