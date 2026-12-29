# 参与 Pic2Sheet

先用[商品样例](examples/products/)复现问题。反馈请注明版本、入口、预期列和实际结果。用虚构编号和合成图片替代客户文件。

## 找到对应代码

| 范围 | 目录 |
| --- | --- |
| OCR、字段匹配和工作簿写入 | [核心](packages/core/pic2sheet/) · [模板协议](packages/contracts/) |
| 调用入口 | [CLI](packages/cli/) · [本机服务](apps/server/) · [Skill](skills/workbuddy/pic2sheet/) |
| 工作台与 Windows 安装 | [Vue](apps/web/) · [Tauri](apps/desktop/) |
| 测试和交付 | [测试](tests/) · [脚本](scripts/) · [发布说明](docs/release.md) |

按[首页](README.md)准备 Windows 环境。新增能力先对照[设计](docs/design.md)和[当前变更](openspec/changes/build-v01-dual-entry/tasks.md)。模板行为变动应同步 Python 校验、JSON Schema、前端解析、示例和测试。请将不相关的修改拆开。

## 提交前

1. 运行[本地检查](docs/verification.md)。界面变更附合成数据的实测截图，列出环境和未覆盖项。
2. 核对 `git status --short -uall`。新增、改名和删除文件时手工审核 [公开文件清单](scripts/public-files.txt)，逐项同步。不要将工作簿、真实图片、模型、虚拟环境、安装器、令牌或私人路径放入清单。
3. 在 PR 中说明改动原因、复现方法、兼容性和检查结果。涉及漏洞时走[私密报告流程](SECURITY.md)。

提交前核对 Git 作者资料是否适合公开。自有贡献沿用 [Apache-2.0](LICENSE)，引用第三方资源请提供来源和许可。
