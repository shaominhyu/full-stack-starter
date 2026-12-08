---
name: knowledge-base-curator
description: >-
  当用户执行 /learn 沉淀项目经验、修改核心架构需同步知识库、治理 GEMINI.md 或 AGENTS.md 膨胀，或巡检知识库死链与预算合规性时使用此技能。
---

# 项目知识库归档与反膨胀治理（Knowledge Base Curator）

本技能用于维护仓库的三层人机共读知识库（`AGENTS.md`/`GEMINI.md` → `docs/` → `.agents/skills/`），确保经验沉淀到正确的层级，使常驻路由文件永久保持精悍（< 100 行）。

## 1. 经验归档分流决策树（`/learn` 落盘准则）

收到需要持久化的经验、架构变更或排障结论时，严格按以下优先级分流，**禁止无差别往 `AGENTS.md` 追加长段落**：

1. **能用静态检查工具拦截的代码规范**
   - 优先写入 `.ast-grep/rules/`（配 `.ast-grep/tests/`）、`pyproject.toml`（Ruff / Mypy / Ty）或 `frontend/biome.json`，**不占文档篇幅**。
2. **多步骤标准操作流程（SOP / Runbook）**
   - 新建或更新 `.agents/skills/<skill-name>/SKILL.md`（并在 `.claude/skills/<skill-name>` 建立指向 `../../.agents/skills/<skill-name>` 的相对软链）。
3. **系统架构、领域模型、研发流程或设计取舍（`docs/`）**
   - 系统拓扑、跨端契约与状态流转 → 更新 `docs/architecture/`（优先用 Mermaid 图表达复杂流转）；
   - 业务术语口径与数据层不变量 → 更新 `docs/domain/glossary-and-invariants.md`；
   - 本地启停、分支协作、质量门禁或部署流程 → 更新 `docs/workflows/`；
   - 不可轻易推翻的设计取舍 → 在 `docs/adr/` 下新增 `NNN-kebab-title.md` 并登记到 `docs/adr/README.md`；
   - 代码契约、工具链或 CI/CD 部署排障案例 → 补充至 `docs/troubleshooting/common-pitfalls.md` 或在 `docs/troubleshooting/` 新建专题并登记到 `docs/troubleshooting/README.md`。
4. **全仓通用致命红线或新顶层主题入口**
   - 仅此类内容可写入根目录 `AGENTS.md`（用一句话红线或一行普通 Markdown 链接 `[标题](相对路径)` 指路，**严禁**使用 `@[标题](路径)` 强制内联语法）。

## 2. `AGENTS.md` 定期重构瘦身流程

当 `AGENTS.md` 接近或超过 **90 行** 时执行瘦身：

1. 核对当前代码库，删除已废弃模块或已被 Linter / `ast-grep` 完全覆盖的文字叮嘱。
2. 合并语义重叠的条目，将超过 3 行的具体操作细节抽离到 `docs/` 或 `.agents/skills/` 中，在 `AGENTS.md` 仅保留一行链接指针。
3. 若下游业务仓库演化出多个独立大型子系统（如 `quant_engine/`、`device_gateway/`），将该子系统专属红线下沉到 `<子目录>/GEMINI.md`，利用目录树就近生效机制隔离上下文。

## 3. 自动化健康检查（每次修改知识库后必跑）

完成任何 `AGENTS.md`、`docs/` 或 `.agents/skills/` 修改后，在仓库或工作树根目录执行校验脚本：

```bash
uv run python .agents/skills/knowledge-base-curator/scripts/check_kb_health.py
```

验收要求：脚本退出码必须为 `0`（确认 `GEMINI.md -> AGENTS.md` 软链正常、`AGENTS.md` < 100 行且 < 24,000 字节、无 `@[...]` 强制内联指令、所有知识库与 README 的 Markdown 相对链接真实可达、所有手写 `SKILL.md` 具备合法 YAML `name` 与 `description`）。
