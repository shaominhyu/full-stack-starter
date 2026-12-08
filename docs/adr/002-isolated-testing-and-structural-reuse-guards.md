# ADR-002：隔离容器测试栈与 AST 结构化复用门禁

- **状态**：Accepted
- **日期**：2026-12-08

## 背景与问题

在多人与多智能体并行（Git Worktree）开发模式下，存在两个高频破坏源：

1. **测试污染本地开发库**：本项目的 Pytest 套件在运行过程中会清理 `item` 与 `user` 表数据；若直接连向日常开发容器（`fullstack-starter-local`），一次测试就会清空开发者本地积累的调试数据，且多个工作树并发跑测试会相互踩踏。
2. **AI 倾向于复制粘贴代码而非复用公共层**：仅在 Prompt 中口头要求「请复用 `crud` 层、不要写重复代码」，随着会话变长很容易失效，导致路由层散落直接操作 ORM 的重复逻辑。

## 决策内容

1. **一次性隔离测试栈**：集成测试、Playwright 浏览器测试与 Compose 启动验证统一通过 [`scripts/test-isolated.sh`](../../scripts/test-isolated.sh) 执行。每次执行自动创建带独立随机项目名（`fullstack-test-*`）与独立数据卷的临时容器栈，跑完立即销毁，与主目录的 `fullstack-starter-local` 完全物理隔离。
2. **用确定性静态规则替代口头叮嘱**：通过 [`scripts/check-duplication.sh`](../../scripts/check-duplication.sh)（并在 PR CI 中强制执行）引入双重结构门禁：
   - **`.ast-grep/rules/`**：在 AST 语法树层面拦截绕过复用层的写法（例如禁止在 `api/routes/` 中直接调用 `Item(...)` 或 `Item.model_validate(...)`，强制走 `crud.create_item`），每条规则配套 `.ast-grep/tests/` 正反例自测。
   - **`jscpd` 基线增量查重**：以 PR 目标分支为基线对比 `backend/app` 与 `frontend/src`，新增克隆片段（`--fail-on-new-clones 0`）直接阻断合入。

## 影响与取舍

- **收益**：多工作树可安全并行执行全套数据库与端到端测试；代码复用红线由编译器级工具兜底，不占用宝贵的常驻提示词篇幅。
- **维护要求**：新增核心领域实体的公共持久化入口时，若存在明确的跨路由复用边界，应同步在 `.ast-grep/rules/` 与 `.ast-grep/tests/` 中补充相应规则与测试样例。
