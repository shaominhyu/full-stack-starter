# 项目核心契约与知识库路由索引

本仓库基于 Full Stack FastAPI Template（FastAPI + SQLModel + PostgreSQL 18 + React + TanStack + Docker Compose），采用**「薄路由层 + 同仓静态/脉络知识库 + 懒加载技能包」**三层人机共读架构（`GEMINI.md` 通过符号链接指向本文件，多智能体工具共享单一事实源且避免重复占用上下文预算）。

## 1. 开发与运行核心工作流

- **分支与工作树先行**：开始修改源码前，必须先读 [Worktree 开发流程](context/guides/worktree-workflow.md)，从最新 `origin/develop` 在 `worktrees/` 下创建或复用 `feat/*` 工作树；日常改动提 PR 合入 `develop`（Squash），生产发布走 `develop → master`（Merge commit）；主工作目录仅用于运行项目、排查与同步分支。
- **启动本地环境**：用户说「启动项目」时，在主工作目录按 [运维手册](context/guides/operations.md) 启动本地服务，优先检查并复用已运行实例，启动后实测页面与 API 健康检查并汇报访问地址及验证结果。
- **隔离验证与查重**：修改源码后，按 [质量检查](context/guides/quality-checks.md) 运行受影响的 `scripts/test-isolated.sh` 隔离测试、类型/Lint 检查及 `scripts/check-duplication.sh`，如实汇报执行命令、结果与未验证项。新增实现前先检索已有调用点，核对输入、权限与事务语义后优先复用。
- **脉络接手与沉淀**：接手任务时先查下方知识库与 [项目脉络](context/README.md)；命中已有主题或收到新证据时，按 [维护约定](context/maintenance.md) 核对依据并自动维护受影响条目（发现实质替换或未决冲突时在回复中提醒用户）。

## 2. 全局绝对红线

- **严禁手改生成产物**：`frontend/src/client/**`、`frontend/src/routeTree.gen.ts` 与 `backend/app/email-templates/**` 均为自动生成产物。后端 OpenAPI 契约变更后必须运行 `bash ./scripts/generate-client.sh`；邮件模板须在 `packages/react-email/` 修改后运行 `bun run email:export`。
- **持久化委派与结构防重**：路由层禁止直接构造受复用规则管控的实体（如 `Item(...)` / `Item.model_validate(...)`，由 `.ast-grep/rules/` 强制拦截），必须委派给 `backend/app/crud.py`。
- **时间、主键与安全基线**：数据库实体统一采用 UUID 主键与 UTC 时间（`datetime.now(UTC)`）；非 `FASTAPI_ENV=development` 环境下严禁保留 `"changethis"` 默认密钥；公开响应 Schema（`*Public`）严禁暴露密码哈希等敏感字段。
- **知识同步与反膨胀纪律**：修改核心架构、认证权限或跨端契约时，同 Commit 同步更新 `docs/` 对应文档。本文件严格控制在 **100 行以内**，仅用普通 Markdown 链接 `[名称](路径)` 做按需指针（**严禁**使用 `@[名称](路径)` 强行内联大文档）；多步操作 SOP 一律下沉至 `.agents/skills/`。

## 3. 项目知识库按需查阅路由（命中对应领域前先阅读）

| 任务或领域 | 按需查阅入口 |
| --- | --- |
| 知识库三层架构、防腐烂机制与新项目衍生指南 | [知识库总览](docs/README.md) |
| 全栈运行拓扑、分层边界、OpenAPI 与邮件编译链路 | [系统架构总览](docs/architecture/overview.md) |
| JWT 登录鉴权状态机、密码哈希透明升级与权限矩阵 | [认证与权限架构](docs/architecture/auth-and-permissions.md) |
| SQLModel Schema 分层约定、数据不变量与业务领域扩展槽 | [领域词典与不变量](docs/domain/glossary-and-invariants.md) |
| 历史关键架构取舍（重构或引入新基础设施前必查） | [ADR 架构决策记录](docs/adr/README.md) |
| 代码契约、配置密钥、AST 查重与工作树软链常见排障 | [代码与工具链排障](docs/troubleshooting/README.md) |
| 环境演进脉络、部署开关疑案与证据链追踪 | [项目脉络索引](context/README.md) |
| 本地服务启停、数据库查看与测试/生产手动部署 | [运维手册](context/guides/operations.md) |
| 后端日常开发、Alembic 迁移与前端本地构建细节 | [后端说明](backend/README.md) · [前端说明](frontend/README.md) · [项目 README](README.md) |

## 4. 按需可执行技能包（`.agents/skills/`）

- 全栈功能切片开发闭环（模型 → 迁移 → CRUD → 路由 → SDK 生成 → 前端与隔离测试）：[fullstack-feature-slice](.agents/skills/fullstack-feature-slice/SKILL.md)
- `/learn` 知识归档分流、`AGENTS.md` 瘦身与知识库健康巡检：[knowledge-base-curator](.agents/skills/knowledge-base-curator/SKILL.md)
- 第三方依赖内置技能发现与软链修复：[library-skills](.agents/skills/library-skills/SKILL.md)
