# 代码契约与工具链高频踩坑速查

## 1. 修改后端接口或模型后，前端编译失败或 `pre-commit` 报 `Generate Frontend SDK` 失败

- **常见症状**：
  - 前端 `bun run build` 报错找不到新字段/新接口，或旧接口参数类型不匹配；
  - 提交时 `prek` / `pre-commit` 的 `generate-frontend-sdk` 钩子失败并产生了未暂存的 `frontend/src/client/` 改动。
- **根因**：后端路由签名、tag、路由函数名或 `models.py` 中的请求/响应 Schema 变更后，OpenAPI 契约发生变化，但尚未同步重生成 `frontend/src/client/`。
- **解决步骤**：
  ```bash
  bash ./scripts/generate-client.sh
  (cd frontend && bun run build)
  ```
  确认前端调用点已适配新生成的 SDK 类型后，将 `frontend/src/client/` 的生成改动一并加入本次提交。

## 2. 启动后端或运行脚本时报错 `ValueError: The value of SECRET_KEY is "changethis"`

- **常见症状**：直接运行 `uv run python ...` 或在容器/部署环境中启动应用时，Pydantic `Settings` 初始化直接抛出 `ValueError`（涉及 `SECRET_KEY`、`DATABASE_URL password` 或 `FIRST_SUPERUSER_PASSWORD`）。
- **根因**：[`backend/app/core/config.py`](../../backend/app/core/config.py) 的 `_enforce_non_default_secrets` 规定：仅当 `FASTAPI_ENV=development` 时对 `"changethis"` 发出 Warning；一旦 `FASTAPI_ENV` 未设置（默认 `None`），则视为非开发环境并强制抛错阻断启动。
- **解决步骤**：
  - 本地临时执行一次性 Python 命令（如导出 OpenAPI）时，显式传入 `FASTAPI_ENV=development`（参考 `scripts/generate-client.sh`）；
  - 测试或生产环境部署前，必须在对应环境的 `.env` 或平台 Secrets 中将上述三个密钥替换为强随机值（可用 `python -c "import secrets; print(secrets.token_urlsafe(32))"` 生成）。

## 3. `scripts/check-duplication.sh` 失败（`ast-grep` 报错或 `jscpd` 检出 `[NEW]` 克隆）

- **常见症状**：本地门禁或 PR 的 `check-duplication` 工作流失败。
- **排查与修复**：
  1. **若是 `ast-grep scan` 报错**（例如 `Create items through crud.create_item`）：说明在 `backend/app/api/routes/` 中直接实例化了受保护模型，改为调用 `backend/app/crud.py` 中的持久化函数即可。
  2. **若是 `jscpd` 报出新增克隆片段**：查看控制台输出的重复起止文件与行号，在后端提取共享函数（放入 `crud.py`、`api/deps.py` 或 `utils.py`），在前端提取共享 Hook 或子组件，然后重新运行：
     ```bash
     git fetch origin develop
     bash scripts/check-duplication.sh origin/develop
     ```

## 4. 新建 `worktrees/*` 工作树后，`.agents/skills/fastapi` 或 `sqlmodel` 软链悬空

- **常见症状**：在新建的 `worktrees/fullstack-feat-*` 目录中查看 `.agents/skills/`，发现 `fastapi` 与 `sqlmodel` 软链指向的 `../../.venv/...` 不存在。
- **根因**：`library-skills` 管理的第三方包内置技能软链指向当前工作树根目录下的 `.venv/lib/python3.14/site-packages/...`，而新建 Git Worktree 默认不会复制主目录未纳入版本控制的 `.venv/`。
- **解决步骤**：在当前工作树根目录安装依赖并校验软链（手写的项目级技能如 `fullstack-feature-slice` 和 `knowledge-base-curator` 是实体目录，不受影响）：
  ```bash
  uv sync --locked
  uvx library-skills --check
  ```
