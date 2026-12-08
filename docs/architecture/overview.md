# 全栈系统拓扑与跨端契约链路

本文档描述 `full-stack-starter` 的运行时拓扑、代码分层职责以及两条核心跨端自动生成流水线（OpenAPI 前端 SDK 与 React Email 邮件模板）。

## 1. 运行时拓扑（本地开发态 vs 生产单源态）

本仓库在本地开发与线上部署采用两种不同的前端托管路径，开发跨端功能（尤其是 CORS、Cookie / LocalStorage 与路由回退）时需注意区分：

```mermaid
flowchart LR
    subgraph Dev["本地开发态 (context/guides/operations.md)"]
        BrowserDev["浏览器"] -->|"http://localhost:5173"| Vite["Vite Dev Server (:5173)"]
        BrowserDev -->|"CORS /api/v1/*"| FastAPIDev["FastAPI Dev (:8000)"]
        FastAPIDev -->|"127.0.0.1:5432"| PGDev["PostgreSQL 18 (Docker)"]
        FastAPIDev -->|"127.0.0.1:1025"| Mailpit["Mailpit (:1025 SMTP / :8025 Web)"]
    end

    subgraph Prod["生产部署态 (FastAPI Cloud / Docker Compose + Traefik)"]
        BrowserProd["浏览器"] -->|"HTTPS 同源请求"| Proxy["Traefik / Cloud Ingress"]
        Proxy -->|"/* 静态资源 + /api/v1/* 接口"| FastAPIProd["FastAPI App (app.frontend 挂载构建产物)"]
        FastAPIProd -->|"postgresql+psycopg://"| PGProd["生产 PostgreSQL"]
        FastAPIProd -->|"SMTP TLS/SSL"| SMTPProd["外部 SMTP 服务"]
    end
```

- **生产同源托管**：构建阶段将 `frontend` 编译静态产物放入 `backend/app/frontend/`，由 [`backend/app/main.py`](../../backend/app/main.py) 末尾的 `app.frontend("/", directory=FRONTEND_DIR)` 在同一域名下直接托管，默认无需配置 `VITE_API_URL`。
- **本地分立运行**：Vite 运行在 `127.0.0.1:5173`，FastAPI 运行在 `127.0.0.1:8000` 并通过 `settings.FRONTEND_HOST` 放行 CORS；PostgreSQL 与 Mailpit 运行在绑定回环地址的 `fullstack-starter-local` Docker Compose 项目中。

## 2. 跨端强类型契约流水线（OpenAPI → 前端 SDK）

前后端之间**禁止手写接口 URL 字符串与请求/响应 TypeScript 类型**，统一由后端代码单向驱动生成：

```mermaid
flowchart LR
    Models["backend/app/models.py<br/>SQLModel 实体与 *Public Schema"] --> Routes["backend/app/api/routes/*.py<br/>response_model & 类型注解"]
    Routes --> AppMain["backend/app/main.py<br/>custom_generate_unique_id: {tag}-{name}"]
    AppMain -->|"导出 OpenAPI JSON"| GenScript["scripts/generate-client.sh<br/>@hey-api/openapi-ts + Biome"]
    GenScript --> ClientSDK["frontend/src/client/<br/>sdk.gen.ts & types.gen.ts (禁手改)"]
    ClientSDK --> UI["frontend/src/routes/ & hooks/<br/>TanStack Query + Router"]
```

- **操作方法名生成规则**：`backend/app/main.py` 中的 `custom_generate_unique_id` 将每个路由的 OpenAPI `operationId` 规范化为 `{route.tags[0]}-{route.name}`，前端生成的 `UsersService.readUserMe()`、`ItemsService.createItem()` 等方法名直接取决于路由所在 tag 与 Python 函数名。因此**重命名后端路由函数属于破坏前端调用点的契约变更**，必须同步运行 `bash ./scripts/generate-client.sh` 并修正前端引用。

## 3. 邮件模板编译流水线（React Email → Jinja2 HTML）

```mermaid
flowchart LR
    TSX["packages/react-email/emails/*.tsx<br/>组件内嵌 {{ variable }} 占位符"] -->|"bun run email:export"| HTML["backend/app/email-templates/*.html<br/>预渲染静态 HTML (禁手改)"]
    HTML -->|"Jinja2 注入运行时上下文"| Utils["backend/app/utils.py<br/>generate_*_email() & send_email()"]
```

- 新增或修改邮件变量时，必须同时修改 `packages/react-email/emails/*.tsx` 中的占位符与 `backend/app/utils.py` 中对应 `generate_*_email()` 传入的 `context` 字典，随后执行 `bun run email:export` 重新导出 HTML。

## 4. 后端与前端分层职责边界

### 后端（`backend/app/`）

| 模块路径 | 核心职责 | 依赖与约束边界 |
| --- | --- | --- |
| `core/config.py` | 读取仓库根目录 `.env`，统一将 `postgres://` / `postgresql://` 规范化为 `postgresql+psycopg://`，并在非 `development` 环境下拦截 `"changethis"` 弱密钥 | 基础设施最底层，不依赖业务模块 |
| `core/db.py` & `alembic/` | SQLAlchemy Engine 初始化、首个超级管理员种子数据（`init_db`）与数据库 Schema 迁移版本链 | 表结构演进一律通过 Alembic 迁移脚本管理，不启用运行时 `create_all` |
| `models.py` | 定义 SQLModel 数据表模型（`table=True`）及 API 输入/输出 DTO Schema | 严禁把包含 `hashed_password` 的表模型直接作为 API `response_model` 返回 |
| `crud.py` | 封装跨路由复用的数据库读写、密码哈希校验与事务提交逻辑 | 受 `.ast-grep/rules/` 保护的实体创建/更新必须在此收敛，不在 `api/routes/` 中散落重复构造 |
| `api/deps.py` | FastAPI 依赖注入：数据库会话生命周期（`SessionDep`）、JWT 解析与用户激活态/超级管理员鉴权（`CurrentUser`） | 统一在此抛出 `401/403/400/404` 鉴权相关 `HTTPException` |
| `api/routes/*.py` | HTTP 参数接收、资源归属权校验（如 `owner_id == current_user.id`）及调用 `crud` 返回 `*Public` 模型 | 保持薄路由层；新增路由模块须在 `api/main.py` 注册 |

### 前端（`frontend/src/`）

| 模块路径 | 核心职责 | 依赖与约束边界 |
| --- | --- | --- |
| `client/` | `@hey-api/openapi-ts` 生成的 Axios 客户端、服务类与类型定义 | **只读生成物**，全局 `baseURL` 与 `auth` Token 读取在 `main.tsx` 统一注入 |
| `routeTree.gen.ts` | TanStack Router 根据 `routes/` 文件目录自动生成的路由树 | **只读生成物**，增删 `routes/` 页面时由构建/开发服务器自动更新 |
| `routes/` | 文件级路由页面：公共认证页（`login`、`signup`、`recover-password`、`reset-password`）与受保护布局 `_layout/` | 受保护路由统一挂载在 `_layout.tsx` 下检查登录态 |
| `hooks/` | `useAuth`（当前用户查询、登录/注册/登出变更）与 Toast/剪贴板等通用交互 Hook | 服务端状态缓存统一归口到 TanStack Query `queryKey` |
| `components/` | 领域业务组件（`Items/`、`Admin/`、`UserSettings/`）与 `components/ui/`（shadcn/ui 基础原语） | 新增表单或弹窗前先检索现有组件，确保通过 `jscpd` 查重门禁 |
