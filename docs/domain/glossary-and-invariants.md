# 领域词典、数据不变量与下游业务扩展槽

本文档定义 Starter 基础领域模型的分层规范与数据层不变量，并为基于本模板孵化的下游业务系统预留领域知识登记区。

## 1. SQLModel 模型五层命名范式

在 [`backend/app/models.py`](../../backend/app/models.py) 中，每个核心持久化实体统一按用途拆分为 5 类 Schema，新增业务实体时应保持一致：

| Schema 后缀 | 示例 | `table=` | 用途与约束 |
| --- | --- | --- | --- |
| `<Entity>Base` | `UserBase`, `ItemBase` | `False` | 跨创建、数据库表和公开返回共享的基础字段与长度/格式校验。 |
| `<Entity>Create` | `UserCreate`, `ItemCreate` | `False` | `POST` 创建接口入参（例如接收明文 `password`，绝不直接存表）。 |
| `<Entity>Update` | `UserUpdate`, `ItemUpdate` | `False` | `PUT` / `PATCH` 更新入参，所有字段设为可选（`None`），配合 `model_dump(exclude_unset=True)` 实现局部更新。 |
| `<Entity>` | `User`, `Item` | `True` | 真实 PostgreSQL 表映射模型，包含 `id`、`created_at`、密码哈希与 `Relationship`。 |
| `<Entity>Public` / `<Entities>Public` | `ItemPublic`, `ItemsPublic` | `False` | API `response_model` 出参契约；列表接口统一封装为 `{ data: list[<Entity>Public], count: int }`，便于前端分页表格统一消费。 |

## 2. 全局数据层不变量（Invariants）

1. **主键类型**：所有业务主表统一使用 `uuid.UUID`（`default_factory=uuid.uuid4`），避免自增整数 ID 在公开 REST URL 中暴露业务规模或被遍历枚举。
2. **时间基准**：所有持久化时间戳统一存储 **UTC 时间**（使用 `datetime.now(UTC)` 工厂函数），前端展示时再按客户端时区格式化。
3. **所有权与级联删除一致性**：
   - 子表外键与父表关系须**双向声明级联删除**（例如 `Item.owner_id` 声明 `ondelete="CASCADE"`，同时 `User.items` 声明 `cascade_delete=True`），确保数据库级与 SQLAlchemy Session 级删除用户时不会残留孤儿记录或触发外键冲突。
4. **局部更新禁止覆盖未传字段**：更新逻辑必须使用 `model_dump(exclude_unset=True)`，区分「前端未传该字段（保持原值）」与「前端显式传 `null`（清空可空字段）」。
5. **配置密钥启动自检**：`Settings._enforce_non_default_secrets` 在非 `FASTAPI_ENV=development` 模式下强制校验 `SECRET_KEY`、`DATABASE_URL` 密码与 `FIRST_SUPERUSER_PASSWORD` 不得为 `"changethis"`，任何新增的高危凭据字段也应纳入该校验器。

---

## 3. 下游业务领域扩展区（新项目初始化填写模板）

> 当你点击 `Use this template` 基于 `full-stack-starter` 开启具体业务项目后，请在此处补充代码本身无法直观体现的**业务专有名词、计算口径与状态约束**，让人类成员与 AI 共享统一的领域语言（Ubiquitous Language）。

### 3.1 业务核心术语表（示例占位）

| 领域术语 | 代码对应实体 / 字段 | 业务定义与边界口径 |
| --- | --- | --- |
| *示例：Item（待替换为真实业务实体）* | `models.Item` | Starter 默认示例资源，归属于单一 `User`（`owner_id`），用于演示 CRUD、权限隔离与 E2E 测试闭环。 |

### 3.2 下游业务不变量检查清单（按业务类型选填）

- **资金 / 金融净值 / 计费类项目**：所有金额、费率、份额与净值字段在 Python 层必须使用 `decimal.Decimal`，PostgreSQL 列类型必须显式指定 `Numeric(precision, scale)`，**严禁使用 `float`**。
- **异步任务 / 硬件或外部状态同步类项目**：在 `docs/architecture/` 下新增状态机文档，明确幂等键（Idempotency Key）、重试退避边界与终态不可逆约束。
