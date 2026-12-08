# 排障案例库索引

遇到报错、构建失败、门禁拦截或部署表现与预期不符时，按症状从以下专题检索：

| 专题文档 | 覆盖的典型症状与查找线索 |
| --- | --- |
| [代码契约与工具链高频踩坑速查](common-pitfalls.md) | 修改后端接口后前端构建报错或 `Generate Frontend SDK` 失败；非开发环境下 `SECRET_KEY is "changethis"` 抛错；`check-duplication.sh` 报 `ast-grep` / `jscpd` 拦截；新建 `worktrees/*` 后第三方包技能软链悬空。 |

## 新增排障案例的规范

使用 `/learn` 或手动沉淀新的排障经验时：

1. 若属于精简的通用开发工具链踩坑，直接追加至 [`common-pitfalls.md`](common-pitfalls.md)。
2. 若属于独立专题（包含复杂触发条件、历史演进背景或核对来源），在本目录下新建 `<symptom-slug>.md`，并在上方表格登记症状关键词与入口链接。
