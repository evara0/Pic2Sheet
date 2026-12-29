# 在 WorkBuddy 中使用 Pic2Sheet 0.1

技能包提供提取流程、示例模板和标准库启动器。OCR 和 Excel 导出由同版本的本地 Pic2Sheet CLI 执行。分发 ZIP 时请一并提供本项目源码或对应的 CLI 环境与本说明。技能包中没有模型、用户照片或项目依赖。

## 准备与验证

如已安装同版本 Windows 桌面版且已取得技能 ZIP，可直接跳到下节。启动器仍需要宿主能执行 Python 3.11 脚本。自行构建时，在 Windows PowerShell 中切换到 Pic2Sheet 开发目录。需要 uv 和 Python 3.11，首次同步需要下载依赖。

```powershell
uv sync --locked
.\.venv\Scripts\python.exe scripts\build_skill.py --verify
```

构建生成 `dist/pic2sheet-workbuddy-0.1.0.zip`。加上 `--verify` 会在临时目录解包并运行实际启动器，使用合成图片“SKU: 00123”和损坏文件验证本地识别、编号前导零、异常行和计数。该检查不包含 WorkBuddy 客户端。

## 在宿主中试用

1. 在 WorkBuddy 的「技能 → 添加技能 → 上传技能」中选择 ZIP，确认技能已启用。参考[官方技能文档](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)。
2. 安装版会登记引擎位置，一般无需填写路径。脚本按 `--cli`、`PIC2SHEET_CLI`、当前用户安装记录、当前 Python 的脚本目录、PATH 的顺序选择引擎。源码用户可以用 `(Resolve-Path .\.venv\Scripts\pic2sheet.exe).Path` 获取绝对路径并显式指定。宿主需允许执行 Python 脚本并读取指定目录。
3. 在样例目录准备一张有清晰标签“SKU: 00123”的图和一张无编号的图片。以下路径按实际情况替换。

> 使用 Pic2Sheet。使用已安装的本地引擎。读取 D:\样本，每图一行，将“编号”或“SKU”右边的文本填入必填列“货号”。将模板另存为 D:\任务\标签.p2s.json，结果写入 D:\任务\清单.xlsx，并报告异常数量。

核对工作簿的“数据结果”工作表。编号应为文本 00123，缺少编号的图片应标记待复核。接着在 PC 端打开刚保存的模板，修改列名后导出新模板，让 Skill 直接使用该文件生成另一个 XLSX。比对列顺序、文本类型、来源和异常。整个宿主流程需在实际 WorkBuddy 版本验收，无法据脚本测试推断客户端已经接受上传。

## 脱离宿主排查

在项目根目录执行，使用自备样本和未使用的输出路径。

```powershell
$skill = "skills\workbuddy\pic2sheet"
.\.venv\Scripts\python.exe "$skill\scripts\run.py" --input "D:\样本" --template "$skill\assets\example.p2s.json" --output "D:\任务\新结果.xlsx"
```

成功会输出 JSON 统计。待复核或失败行不等于命令失败。非零退出时检查 CLI 路径、模板、可读目录和输出是否已存在。CLI 执行本地识别，WorkBuddy 会话仍适用宿主所选模型和数据策略。
