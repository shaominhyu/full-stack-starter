---
name: fullstack-feature-slice
description: >-
  当需要新增或修改贯通 SQLModel 数据模型、Alembic 数据库迁移、CRUD 复用层、FastAPI 路由、自动生成的前端 OpenAPI SDK 以及 React 页面与隔离测试的全栈功能切片时使用此技能。
---

# 全栈功能切片开发闭环（Full-Stack Feature Slice）

在开发贯通前后端的新业务模块或字段扩展时，严格按以下 6 步顺序推进，避免跨端类型失步或触发 AST 查重门禁拦截。

## 前置准备

1. 确认已在 `worktrees/` 下的 `feat/*` 任务工作树中操作（参见 [`docs/workflows/worktree-workflow.md`](../../../docs/workflows/worktree-workflow.md)）。
2. 先查阅 [`docs/domain/glossary-and-invariants.md`](../../../docs/domain/glossary-and-invariants.md) 与 [`docs/architecture/auth-and-permissions.md`](../../../docs/architecture/auth-and-permissions.md)，确认新实体的所有权隔离策略（Owner-or-Superuser vs 全局管理员）与字段精度不变量。

## 执行步骤

### 第 1 步：定义 SQLModel 五层 Schema 与数据库迁移

1. 在 `backend/app/models.py` 中按 `<Entity>Base`、`<Entity>Create`、`<Entity>Update`、`<Entity>(table=True)`、`<Entity>Public` / `<Entities>Public` 五层模式声明模型（UUID 主键 + `get_datetime_utc` + 双向级联删除）。
2. 在本地开发数据库已启动的前提下，进入 `backend/` 生成并验证 Alembic 迁移脚本：
   ```bash
   (cd backend && uv run alembic revision --autogenerate -m "Add <entity> table")
   ```
   打开生成的 `backend/app/alembic/versions/*.py` 人工核对字段类型、索引与 `ondelete="CASCADE"` 约束是否完整。

### 第 2 步：在 `crud.py` 收敛持久化逻辑（含按需补充 `ast-grep` 规则）

1. 先检索 `backend/app/crud.py` 是否有可复用的查询或写入逻辑。
2. 将实体的创建与复杂更新函数写入 `backend/app/crud.py`（局部更新统一使用 `model_dump(exclude_unset=True)`）。
3. 若该实体的创建必须强制收口于 `crud` 函数，参照 `.ast-grep/rules/reuse-item-creation.yml` 与 `.ast-grep/tests/` 同步补充结构化防重规则与正反例测试。

### 第 3 步：编写薄路由层并挂载

1. 在 `backend/app/api/routes/` 下新增或更新路由模块，通过 `SessionDep` 与 `CurrentUser`（或 `get_current_active_superuser`）注入依赖。
2. 明确声明 `response_model` 为 `*Public` / `*sPublic` 或 `Message`，并在 `backend/app/api/main.py` 注册新路由。

### 第 4 步：一键重生成前端 OpenAPI 强类型客户端

严禁手写 `frontend/src/client/`。从工作树根目录运行：

```bash
bash ./scripts/generate-client.sh
```

确认 `frontend/src/client/sdk.gen.ts` 与 `types.gen.ts` 已生成预期的方法名（格式由 `{tag}-{route_name}` 决定）。

### 第 5 步：实现前端路由、组件与缓存失效

1. 先检索 `frontend/src/components/` 复用已有的表格、分页、弹窗与表单结构（确保不会引入被 `jscpd` 拦截的克隆代码）。
2. 在 `frontend/src/routes/_layout/` 下新增受保护页面，使用生成的 `*Service` 配合 TanStack Query `useQuery` / `useMutation`，并在 `onSettled` 中调用 `queryClient.invalidateQueries` 刷新列表缓存。

### 第 6 步：运行隔离验证门禁与文档同步

从工作树根目录按改动范围执行闭环验收（参见 [`docs/workflows/quality-checks.md`](../../../docs/workflows/quality-checks.md)）：

```bash
(cd backend && uv run --locked bash scripts/lint.sh)
(cd frontend && bun run build)
bash scripts/test-isolated.sh backend
bash scripts/test-isolated.sh browser
git fetch origin develop
bash scripts/check-duplication.sh origin/develop
```

若本次切片新增了核心领域实体或改变了权限边界，提交前同步更新 `docs/domain/glossary-and-invariants.md` 或 `docs/architecture/`，并运行 `uv run python .agents/skills/knowledge-base-curator/scripts/check_kb_health.py`。
