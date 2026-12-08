# 认证状态机、密码安全与权限矩阵

本文档说明系统的身份认证链路、抗时序攻击与密码哈希无感升级机制，以及资源级访问控制规则。

## 1. 登录签发与全局鉴权失效闭环

```mermaid
sequenceDiagram
    participant U as 浏览器 (React + TanStack Query)
    participant API as FastAPI (/api/v1)
    participant CRUD as app/crud.py & security.py
    participant DB as PostgreSQL

    U->>API: POST /login/access-token (username=email, password)
    API->>CRUD: crud.authenticate(session, email, password)
    CRUD->>DB: 按 email 查询 User
    alt 用户不存在
        CRUD->>CRUD: verify_password(password, DUMMY_HASH)<br/>恒定时间 Argon2 校验防邮箱枚举
        CRUD-->>API: None -> HTTP 400
    else 用户存在
        CRUD->>CRUD: password_hash.verify_and_update()
        opt 命中旧算法 (如 Bcrypt) 或旧参数
            CRUD->>DB: 自动透明回写最新 Argon2id 哈希
        end
        CRUD-->>API: User (校验 is_active)
        API-->>U: { access_token: HS256 JWT (sub=user.id, exp=8d), token_type: "bearer" }
    end

    U->>U: 存入 localStorage["access_token"]
    U->>API: 业务请求携带 Authorization: Bearer <token>
    API->>DB: deps.get_current_user 校验签名、用户存在且 is_active
    alt Token 过期 / 签名无效 / 权限不足返回 401 或 403
        API-->>U: HTTP 401 / 403
        U->>U: main.tsx QueryCache/MutationCache 全局拦截<br/>清除 access_token 并重定向至 /login
    end
```

### 关键安全设计细节（修改认证模块时严禁破坏）

1. **防时序侧信道枚举（`DUMMY_HASH`）**：在 [`backend/app/crud.py`](../../backend/app/crud.py) 的 `authenticate()` 中，当邮箱不存在时**不能立即返回**，而是对预置的 Argon2 `DUMMY_HASH` 执行一次完整哈希校验，使「邮箱不存在」与「密码错误」的接口响应耗时保持一致。
2. **双哈希器无感升级（`pwdlib`）**：[`backend/app/core/security.py`](../../backend/app/core/security.py) 按顺序注册了 `(Argon2Hasher(), BcryptHasher())`。新密码一律使用首位的 **Argon2** 哈希；历史遗留的 Bcrypt 密码在用户下次成功登录时通过 `verify_and_update` 自动重哈希为 Argon2 并落库。
3. **前端 `401 / 403` 全局处理**：[`frontend/src/main.tsx`](../../frontend/src/main.tsx) 的 `handleApiError` 会对任何返回 `401` 或 `403` 的 Query / Mutation 清空本地 `access_token` 并强制跳转 `/login`。**注意影响**：如果某个普通业务接口对「已登录但无某资源权限」返回 `403`，前端当前默认行为也会触发登出跳转；若下游业务需要「保持登录态仅提示无权限」，需在扩展 RBAC 时同步调整 `main.tsx` 对 `401`（未认证）与 `403`（已认证但无权限）的区分策略。

## 2. 账户与会话状态流转

```mermaid
stateDiagram-v2
    [*] --> Anonymous: 未持有效 Token
    Anonymous --> ActiveSession: 注册 (/users/signup) 或管理员创建后<br/>通过 /login/access-token 登录
    ActiveSession --> Anonymous: 主动登出 / Token 过期 (8天) / 收到 401·403
    ActiveSession --> InactiveBlocked: 管理员将 user.is_active 设为 false
    InactiveBlocked --> Anonymous: deps.get_current_user 拦截返回 HTTP 400
    Anonymous --> PasswordResetting: 请求 /password-recovery/{email}<br/>签发 48h 重置 JWT 并发送邮件
    PasswordResetting --> Anonymous: 提交 /reset-password/ 校验通过并更新 Argon2 密码
```

## 3. 角色与资源级权限矩阵

系统内置两级身份标识（`User.is_active` + `User.is_superuser`），资源级隔离遵循 **Owner-or-Superuser** 模式：

| 操作域 | 匿名用户 | 普通激活用户 (`CurrentUser`) | 超级管理员 (`get_current_active_superuser`) |
| --- | --- | --- | --- |
| 公开注册 `/users/signup` | 允许（默认 `is_active=True, is_superuser=False`） | 允许 | 允许 |
| 读写个人信息 `/users/me`、改密、注销自身 | 拒绝 (`403`) | 允许（超级管理员禁止删除自身账号以防锁死系统） | 允许（但不可 `DELETE /users/me`） |
| 用户管理 `/users/`（列表、创建、修改他人 `is_superuser`、删除他人） | 拒绝 (`403`) | 拒绝 (`403`) | 允许 |
| 业务资源 `/items/` 列表与单条增删改查 | 拒绝 (`403`) | **仅限 `item.owner_id == current_user.id`**（越权返回 `403`） | 全量读写所有用户的记录 |
| 私有测试接口 `/private/users/` | 仅当 `FASTAPI_ENV == "development"` 时在 `api/main.py` 挂载（供 Playwright 测试快速造数，生产环境不注册路由） | 同左 | 同左 |
