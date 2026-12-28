## Context

V0.1 是双入口的第一个纵向切片。开发使用本地仓库 main 的规划提交和独立 feat/v01 分支。

## Goals / Non-Goals

共同目标为导入、配置、识别、复核状态、导出。先跑通开发模式，不承诺生产安装、模型重分发或云端能力。

## Decisions

- 锁定模板形状 `{"schema_version":"1.0","name":"商品","row_mode":"one_image_one_row","fields":[{"id":"sku","name":"编号","type":"text","source":"ocr","extract":{"method":"anchor","keywords":["编号"],"direction":"right"},"required":true}]}`。另支持 source=filename，省略 extract。列有序、标识和列名唯一。预留“状态”“原因”“来源图片”。
- 先匹配同块标签后文字，再匹配同一行右侧最近文字。冲突留空待复核。输出“数据结果”，用户列后追加来源图片、状态、原因。文件名稳定排序，坏图保留失败行。
- CLI `pic2sheet run --input DIR --template FILE --output NEW.xlsx --json`。HTTP 使用 multipart POST /api/run，template 为 JSON 字符串，files 为重复图片字段，成功直接返回 XLSX，错误 JSON detail。GET /api/schema 返回同一模型的 Schema。浏览器上传文件内容，不提供任意服务器路径读取。
- CLI 与 API 调用 pic2sheet.run_batch(images, template, output)，images 为路径序列，template 为 Template 对象，output 为新路径。返回 JSON 可序列化统计。PC 可用浏览器验收，另行验证 Tauri 原生启动。

## Risks / Trade-offs

本机推理速度和模型精度待测。固定依赖和一组生成样本用于回归。浏览器上传有内存成本，V0.1 小批同步，后续改任务队列。模板版本不兼容时拒绝执行。
