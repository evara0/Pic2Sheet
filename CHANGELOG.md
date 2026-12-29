# 更新记录

## [v0.1.0-beta.1](https://github.com/evara0/Pic2Sheet/releases/tag/v0.1.0-beta.1) · 预发布

- Windows 工作台支持批量导入、配置定位词、从 XLSX 表头建列及导入导出 JSON 模板。
- 本地 OCR 按图片生成行，编号按文本保存，缺失必填项和冲突值进入复核，坏图保留失败原因。
- 输出预览从导出工作簿读取，修复多列及横向滚动时表头错位，缩小并固定定位词输入框。
- Windows x64 安装测试版包含 OCR 引擎、模型及 WebView2 离线安装器。卸载时检查安装路径，保护其他安装。
- WorkBuddy Skill 启动器支持查找当前用户安装的引擎。客户端调用及严格断网测试进度见[验收记录](docs/verification.md)。
