## Why

先验证相同图片和字段在 WorkBuddy 与 Windows 入口下可复现，降低两套独立脚本造成的维护成本。

## What Changes

- 创建本地一图一行流水线、JSON 模板、CLI、Skill 和 Windows 工作台原型。
- 提供两端互通与坏图验收，保留明确的失败结果。
- 暂不交付云端 API、数据库恢复、安装器或自动推断规则。

## Capabilities

### New Capabilities
- `batch-extraction`: 通过两个入口使用同一模板执行批量图片转 XLSX。

### Modified Capabilities

无。

## Impact

新增 Python 包、Vue 工作台、桌面壳和 WorkBuddy 技能。只读源图，仅在指定位置生成新结果。
