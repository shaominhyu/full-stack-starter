# 排障检索入口

遇到报错、构建失败或运行表现与预期不符时，按问题性质从以下两个入口检索：

| 问题类型 | 查阅位置 | 说明 |
| --- | --- | --- |
| **代码契约、配置校验、查重门禁与工作树工具链共性踩坑** | [代码契约与工具链高频踩坑速查](common-pitfalls.md) | 适用于所有基于本 Starter 开发的分支与下游项目（OpenAPI SDK 未同步、默认密钥报错、AST/jscpd 拦截、工作树技能软链修复等）。 |
| **本仓库特定 CI/CD 流水线演进与环境部署疑案** | [项目脉络问题库](../../context/questions/)（首页见 [context/README.md](../../context/README.md)） | 例如 [合并后为什么没有看到 FastAPI Cloud 发布？](../../context/questions/cloud-deploy-trigger.md)，附带具体历史提交与配置变更证据链。 |

## 新增排障记录的归档原则

- 如果是**代码框架或开发工具链的共性机制问题**（任何克隆本模板的人都会遇到），补充到 [`common-pitfalls.md`](common-pitfalls.md) 或在本目录下按症状新建专题 Markdown。
- 如果是**本仓库某次工作流调整、环境变量开关或线上部署策略引起的变化**，按 [`context/questions/README.md`](../../context/questions/README.md) 模板记录并登记到 [`context/README.md`](../../context/README.md)。
