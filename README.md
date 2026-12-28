# Pic2Sheet

通用批量图片转 Excel。用户在 WorkBuddy 中描述字段，或在 Windows 工作台配置模板。两个入口使用同一套本地识别和导出逻辑。

- [产品与架构、版本路线](docs/design.md)
- [V0.1 技术协议](openspec/changes/build-v01-dual-entry/design.md)
- [并行任务和交付检查](openspec/changes/build-v01-dual-entry/tasks.md)
- [验收场景](openspec/changes/build-v01-dual-entry/specs/batch-extraction/spec.md)

采用 OpenSpec spec-driven。用 `openspec validate build-v01-dual-entry --strict` 核验规划。开发在独立 worktree 进行。
