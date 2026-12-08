# ADR-001：OpenAPI 强类型客户端与邮件模板生成产物管控

- **状态**：Accepted
- **日期**：2026-12-08

## 背景与问题

在 FastAPI + React 全栈开发中，手写前端接口请求函数、TypeScript DTO 类型与后端 Pydantic/SQLModel 模型极易在迭代中产生字段漂移（例如后端字段改名或改为可空，前端编译期毫无感知，直到线上运行时才报错）。同理，直接手写内嵌表格样式的兼容 HTML 邮件模板既难维护又容易破坏各邮件客户端渲染。

## 决策内容

1. **后端单一契约源**：以 FastAPI 自动导出的 OpenAPI Schema 为唯一接口事实源，并在 [`backend/app/main.py`](../../backend/app/main.py) 中通过 `custom_generate_unique_id` 将 `operationId` 固定为 `{tag}-{route_name}`，确保生成的 TypeScript SDK 方法名简短且确定。
2. **生成产物入库且只读**：
   - 前端接口客户端统一由 [`scripts/generate-client.sh`](../../scripts/generate-client.sh) 调用 `@hey-api/openapi-ts` 生成至 `frontend/src/client/`，并通过 `.pre-commit-config.yaml` 中的 `generate-frontend-sdk` 钩子自动检测同步。
   - 邮件模板统一在 `packages/react-email/` 中用 React Email TSX 编写（保留 Jinja2 `{{ variable }}` 占位符），通过 `bun run email:export` 导出静态 HTML 至 `backend/app/email-templates/`。
3. **严禁人工或 AI 直接编辑生成目录**：任何对 `frontend/src/client/**`、`frontend/src/routeTree.gen.ts` 与 `backend/app/email-templates/**` 的手改都会在下一次生成时被无情覆盖。

## 影响与取舍

- **收益**：后端接口签名或响应字段一旦发生破坏性变更，`generate-client.sh` + `bun run build` 会在本地和 CI 编译期立刻精准报出所有受影响的前端组件行号。
- **维护要求**：重命名后端路由函数或调整 tag 时，必须将其视为跨端 API 变更，同步重新生成客户端并更新前端调用方。
