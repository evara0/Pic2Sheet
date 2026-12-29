# Pic2Sheet · 批量图片转 Excel

把一批商品标签、包装照片或业务截图整理成一张 Excel 表。**你定义列名和定位词，Pic2Sheet 在本机识别，每张图片占一行。** 同一套规则可以保存下来，下次换一批图片直接用。

[试用样例](examples/products/) · [Windows 指南](docs/desktop.md) · [WorkBuddy Skill](docs/skill.md) · [开发与贡献](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

## 下载 v0.1.0-beta.1

| 下载 | 使用方式 |
| --- | --- |
| **[Windows x64 安装包 · 386.43 MiB](https://github.com/evara0/Pic2Sheet/releases/download/v0.1.0-beta.1/Pic2Sheet_0.1.0_x64-setup.exe)** | 双击安装，内含本地 OCR 模型，无需命令行。 |
| **[WorkBuddy Skill 压缩包](https://github.com/evara0/Pic2Sheet/releases/download/v0.1.0-beta.1/pic2sheet-workbuddy-0.1.0.zip)** | 先安装桌面版或配置本地 CLI，再按[说明](docs/skill.md)导入 ZIP。宿主需能运行 Python 3.11。 |

这是[预发布版](https://github.com/evara0/Pic2Sheet/releases/tag/v0.1.0-beta.1)，包内版本显示为 0.1.0。安装包未签名，下载后可核对 [SHA-256 校验值](https://github.com/evara0/Pic2Sheet/releases/download/v0.1.0-beta.1/SHA256SUMS.txt)。严格断网安装和 WorkBuddy 客户端调用仍待验证。

![商品清单模板把“编号”映射到“货号”，三张合成标签中有一张缺少货号](docs/images/workbench.png)

*Windows Edge 工作台实测。上图使用仓库内三张合成图片，预览来自真实本地 OCR。*

## 用三张图片试一次

1. 打开工作台，选择 [01.png](examples/products/01.png)、[02.png](examples/products/02.png)、[03.png](examples/products/03.png)。
2. 点 **导入模板**，选择 [商品清单模板](examples/products/template.p2s.json)。图片上的“编号”对应表格里的“货号”，“名称”对应“商品名称”。
3. 点 **开始识别**，核对预览后点 **下载 Excel**。打开“数据结果”工作表，检查货号的前导零和最后一行。

| 货号 | 商品名称 | 来源图片 | 状态 | 原因 |
| --- | --- | --- | --- | --- |
| `00123` | 保温水杯 | 01.png | 正常 | |
| `00124` | 双肩背包 | 02.png | 正常 | |
| | 折叠雨伞 | 03.png | 待复核 | 缺少货号 |

## 换成自己的图片

- **已有 Excel 表头**　导入 `.xlsx`，工作台从第一张工作表的第一行生成列，默认以列名定位。按图片上的文字调整定位词并勾选必填，导出 JSON 便于复用。结果另存为新工作簿，不继承原表样式或公式。
- **同一个字段有不同叫法**　如“编号”和“SKU”，在同一列的定位词框里分两行填写。引擎先找标签后面的值，再找同行右侧最近的文字。多个不同候选会留空并标为待复核。
- **需要追查原图**　结果自动追加来源图片、状态和原因。损坏图片保留失败行。“正常”表示通过模板检查，重要数据仍需核对原图。

| 你想做什么 | 入口 |
| --- | --- |
| 鼠标配置列、预览、下载 | [Windows 工作台](docs/desktop.md)，安装版在本机管理引擎 |
| 在脚本中批处理文件夹 | [CLI 示例](examples/products/README.md)，使用同一份模板 |
| 在 WorkBuddy 中描述字段 | [实验性 Skill](docs/skill.md)，启动脚本可复用已安装引擎 |

## 从源码运行

Windows x64，准备 Python 3.11、uv 和 Node.js 24。在仓库根目录打开 PowerShell，首次安装依赖需要联网。

```powershell
uv sync --locked
npm --prefix apps/web ci
npm --prefix apps/web run build
.\.venv\Scripts\pic2sheet.exe serve
```

打开 [本机工作台](http://127.0.0.1:8765/)，按 Ctrl+C 停止。OCR 使用 RapidOCR、PP-OCRv6 Small 和 ONNX Runtime CPU，无需云端 OCR 密钥。模型随 Python 依赖安装，Git 仓库不保存权重。WorkBuddy 会话的数据处理取决于宿主及其模型设置。

## 当前范围

工作台支持 JPG、PNG、BMP、WebP 和 TIFF。每批最多 200 张、合计 200 MiB，单张最多 20 MiB 和 2500 万像素。适合有固定文字标签的图片。当前没有多行表格还原、框选、断点续跑或云端识别。

[架构与路线](docs/design.md) · [模板规范](packages/contracts/template.schema.json) · [测试记录](docs/verification.md) · [安装包构建](docs/windows-installer-development.md) · [发布检查](docs/release.md)

Pic2Sheet 自有代码采用 [Apache-2.0](LICENSE)。模型、运行时和其他依赖见[第三方说明](THIRD_PARTY_NOTICES.md)。报告问题前请阅读[安全与隐私说明](SECURITY.md)。
