# 0.1.0 开发验收

本地验收使用基于 `88e25aa` 的 `feat/v01` 开发工作树，关联 `build-v01-dual-entry`。Windows x64、Python 3.11.18、uv 0.13.13、Node 24.14、RapidOCR 3.10.1、ONNX Runtime CPU。全部使用合成图片。工作区结果仅用于开发验收，无正式发布 ID。

## 复现

从项目根目录打开 PowerShell，先准备 uv 和 Node.js 24。主检查需要 Git 检出，首次拉取依赖需要联网。

```powershell
uv sync --locked
npm --prefix apps/web ci
uv run --locked python scripts/ci.py
```

[Windows CI](../.github/workflows/ci.yml) 运行相同检查。JUnit 记录在 `.local/pytest.xml`，技能包写入 `dist/`。失败时先检查命令输出，在独立目录修复并重跑，不能沿用上次的包。各提交的线上检查结果见 [GitHub Actions](https://github.com/evara0/Pic2Sheet/actions/workflows/ci.yml)。

以下附加检查需要 Edge、微软雅黑、Playwright 和 OpenSpec CLI。保持回环端口 18765 和 18766 空闲。

```powershell
uv run --locked --with playwright==1.66.1 python scripts/check_browser.py
uv run --locked --with playwright==1.66.1 python scripts/check_preview.py
openspec validate build-v01-dual-entry --strict
```

## 本地验收记录

| 类别 | 结果与依据 |
| --- | --- |
| 源码准备 | [公开清单](../scripts/public-files.txt) 共 80 个文件，包含锁文件、图标、合成样例与文档。比对候选文件、检查本地链接和常见敏感文本。另检查历史元数据，源码快照不含 Git 历史。 |
| 格式及静态检查 | Ruff 直传 18 个 Python 文件和 pyproject.toml 并核对扫描范围，静态检查通过，18 个 Python 文件格式通过。Vue 类型检查与生产构建通过。actionlint 1.7.12 本地检查通过。 |
| 功能 | Python 8 项、Node 3 项通过，均无跳过。覆盖模板、关键词、单元格类型、损坏图片、工作簿读取、请求限制、安装发现模拟和打包检查。 |
| 失败路径 | 临时样例验证缺文件、断链、模拟令牌、压缩包内容变更和额外路径均被拒绝。模拟空报告、缺项、跳过均失败。注入未使用导入触发 Ruff F401，非零退出传回执行入口。 |
| 真实 OCR | 生成三种状态，HTTP 与 Skill 启动脚本逐单元格比对值、类型和排序，已有输出拒绝覆盖。为避免使用系统安装的其他版本，回归测试显式指定当前环境的 CLI。 |
| Skill | 已解包核对文件名及内容，实际使用临时中文路径测试正常图与损坏图片，读回统计和 XLSX。宿主内行为单独验收。 |
| 许可和模型 | 三个 RapidOCR 文件的 SHA-256、模型说明和许可证核对通过。另见[第三方说明](../THIRD_PARTY_NOTICES.md)。 |

## 浏览器与安装版本

- **真实本地服务**　Edge 无头视口 1360 × 850。导入 Skill 模板，修改列名，导出 JSON 并下载工作簿，再由启动脚本处理同一组样例。另用[商品样例](../examples/products/)验证首页展示的 15 个预览单元格和下载后的文本型编号。完整页面截图写入 `.local/workbench.png`，公开副本见[首页截图](images/workbench.png)。
- **模拟结果**　Edge 在宽度 800、1360 和 1920 像素下测试八列、两行、长文件名，检查横向滚动两端的表头与数据单元格。左边界和宽度差均小于 0.5 像素。截图在 `.local/preview-alignment.png`。
- **Windows 开发安装包**　构建、清理、更新与待测范围见[安装记录](windows-installer-development.md)。发布条件见[发布检查](release.md)。本机运行不代表完全断网环境。

## 分发材料初查

核对了 Python 运行依赖 43 项、网页锁文件中非开发依赖 46 项和 Windows x64 Cargo 正常依赖 203 项。Cargo 树使用以下命令复现。

```powershell
cargo tree --locked --prefix none --format "{p}" --target x86_64-pc-windows-msvc --edges normal --manifest-path apps/desktop/src-tauri/Cargo.toml
```

本地审阅附件 `dist/Pic2Sheet-0.1.0-license-review.zip` 包含 292 条清单记录及可取得的许可文件或来源说明，未加入仓库。部分 Rust 许可来自 crate 所列上游提交。lodash-unified 1.0.3 仅提供 MIT 元数据，需进一步核对署名。清单范围与实际运行包不完全相同，正式发布前还须核对原生库、安装器及运行时。未完成二进制再分发合规审查。

## 未覆盖

尚未进行 WorkBuddy 客户端导入和自然语言调用、严格断网虚拟机安装与识别、正式版本升级回退、业务精度评估和千图压测。人工验收尚未执行。数据库迁移、远程服务器部署和线上激活不适用于当前本地工具。
