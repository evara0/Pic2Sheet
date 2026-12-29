# GitHub 发布检查

## 首次公开源码

建议仓库名为 **Pic2Sheet**。About 可使用“Windows 本地批量图片转 Excel，自定义列与定位词，支持 JSON 模板复用、XLSX 表头导入与异常复核”。建议主题为 `ocr`、`excel`、`xlsx`、`windows`、`rapidocr`、`tauri`、`vue`、`workbuddy`。

1. 检查 [README](../README.md) 的样例和状态。核对分支包含完整实现，避免只公开规划文档。检查作者邮箱与历史文件，当前文件的脱敏不会修改历史提交。可用下方的无历史快照作为首次公开的内容来源，经审阅后再为公开仓库建立提交。
2. 在 Windows 项目根目录按[验收步骤](verification.md)运行检查，再执行下面的命令。审阅文件清单、差异和截图。脚本仅检查常见敏感文本、文件范围、格式头和本地链接，不能替代人工隐私审查。
3. 获授权后发布源码，检查默认分支首页、样例链接和 Actions 运行结果。仓库设置中按需启用漏洞私报。确认 README 不引用尚未存在的附件。

```powershell
uv run --locked python scripts/check_public.py --zip
```

[审阅脚本](../scripts/check_public.py) 比对 Git 已跟踪及未忽略的候选文件与[逐项清单](../scripts/public-files.txt)。额外路径、文件缺失或内容检查失败会中止。仅将已审查的工作区字节写入 `dist/Pic2Sheet-source-review-*.zip`，回读核对后在旁边写出 SHA-256。包不含 Git 历史、模型、依赖、构建产物或业务输入输出。它用于审阅，不能作为已签名的正式版本。修改文件后重新检查并生成新包。

## 准备 Windows 和 Skill 预发布

1. 在 Windows x64 干净隔离检出中确认 `git status --porcelain` 为空，记录 `git rev-parse HEAD` 的完整结果。核对 Python、两个 npm 包、Cargo 和 Tauri 版本一致。保存系统、构建工具版本和锁文件摘要。若锁文件或源码变化，重新开始。
2. 执行[自动化检查](verification.md)，再按[构建记录](windows-installer-development.md)打包。仅使用同次检查的 `dist/pic2sheet-workbuddy-0.1.0.zip` 和同一检出新构建的安装程序。核对[第三方说明](../THIRD_PARTY_NOTICES.md)、最终文件清单和签名状态。构建失败后保留日志，修复后从新检出重试。
3. 用实际待发布文件完成安装、升级、严格断网、识别和卸载测试，验证 Skill 发现本地引擎及 WorkBuddy 客户端调用。记录每项环境、结果及失败原因。保存发布前最终文件摘要。签名会改变文件，签名后须重新计算并验证。
4. 获授权后在 GitHub Releases 创建对应提交的预发布。附安装器、技能包、`SHA256SUMS.txt`，列出系统要求、是否签名、安装方法、限制和已知问题。核对下载文件摘要后再更新首页下载入口。源码仓库不存放这些附件。
5. 每个版本独立保存提交、检查报告、工具版本、许可清单、摘要和实测记录。重试上传时沿用已验收原文件。变动后重新构建并验收。发现问题时停止分发，保留证据和上一版，先备份模板与结果，再按已验证的方式恢复上一版。首次发布无旧版时停止安装并保留用户文件。

在干净候选构建目录生成摘要的 PowerShell 示例使用当前项目版本。

```powershell
$ErrorActionPreference = 'Stop'
$files = @(
  'apps/desktop/src-tauri/target/release/bundle/nsis/Pic2Sheet_0.1.0_x64-setup.exe'
  'dist/pic2sheet-workbuddy-0.1.0.zip'
)
$hashes = Get-FileHash -LiteralPath $files -Algorithm SHA256
$hashes | ForEach-Object { "$($_.Hash.ToLowerInvariant())  $(Split-Path -Leaf $_.Path)" } |
  Set-Content -Encoding ascii dist/SHA256SUMS.txt
```

摘要用于比对文件内容，不能认证发布者身份。当前工作流仅检查，不推送、创建标签或发布附件。
