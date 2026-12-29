# 从商品标签到商品清单

三张 PNG 都是合成测试图。第一张的两行文字顺序与 Excel 列顺序相反，用来说明取值依赖定位词。第三张只有名称，货号应为空。

| [01.png](01.png) | [02.png](02.png) | [03.png](03.png) |
| --- | --- | --- |
| ![保温水杯](01.png) | ![双肩背包](02.png) | ![缺少编号的折叠雨伞](03.png) |

在工作台导入三张图片和 [template.p2s.json](template.p2s.json)，开始识别。也可以按[首页](../../README.md)准备依赖后，从仓库根目录运行下面的命令。

```powershell
New-Item -ItemType Directory -Force .local | Out-Null
.\.venv\Scripts\pic2sheet.exe run --input examples/products --template examples/products/template.p2s.json --output .local/products.xlsx --json
```

期望有 3 行，正常 2 行、待复核 1 行、失败 0 行。货号为文本 `00123`、`00124` 和空值。CLI 拒绝覆盖已有文件，再次运行请换输出名。测试用的损坏图片由 [make_demo.py](../../scripts/make_demo.py) 另行生成，不含在这组图片内。
