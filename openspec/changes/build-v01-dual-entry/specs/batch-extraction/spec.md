## ADDED Requirements

### Requirement: 共享模板
两个入口 SHALL 读取同一版本模板并保留列顺序与文本类型。

#### Scenario: 模板互通
- **WHEN** 用户在 PC 导入 Skill 生成的模板再导出给 CLI
- **THEN** 同一引擎及图片产生相同的列、单元格值与类型

#### Scenario: 无效配置
- **WHEN** 字段重名或模板版本不支持
- **THEN** 两端报告错误且不生成工作簿

### Requirement: 本地批处理
引擎 SHALL 对每个输入文件生成可追溯的结果行，允许单图失败。

#### Scenario: 同行提取
- **WHEN** 标签右侧出现编号 00123
- **THEN** XLSX 按文本保留 00123 和来源图片

#### Scenario: 缺失与损坏
- **WHEN** 批中包含缺少必填字段的图和损坏图片
- **THEN** 分别标记待复核、失败，其他行继续导出

### Requirement: 双端输出
系统 SHALL 允许用户在本地通过 Skill 或 PC 编辑字段、运行并取得新 XLSX。

#### Scenario: 保护既有结果
- **WHEN** 命令行输出路径已存在
- **THEN** 拒绝覆盖并返回非零状态
