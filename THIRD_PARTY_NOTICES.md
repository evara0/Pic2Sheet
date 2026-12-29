# 第三方组件与模型

[Apache-2.0](LICENSE) 适用于 Pic2Sheet 自有代码。以下记录主要组件来源，分发时保留各上游的许可证、版权和署名。完整依赖版本由仓库内 `uv.lock`、两个 `package-lock.json` 和 `Cargo.lock` 记录。

## OCR 模型

当前锁定 [RapidOCR 3.10.1](https://pypi.org/project/rapidocr/3.10.1/)。RapidOCR Authors 提供引擎，模型权重来自 [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR)，版权归百度及相应权利人。RapidOCR 将上游模型转换或重新封装为 ONNX。Pic2Sheet 使用依赖包中的原文件，未修改权重。

依赖包的 `rapidocr-3.10.1.dist-info/licenses/MODEL_LICENSES.md` 列明下表模型适用 Apache-2.0，参阅[上游来源和许可说明](https://github.com/RapidAI/RapidOCR/blob/main/python/MODEL_LICENSES.md)。此说明不覆盖单独发布的字体、字典或运行时。

| 用途 | 文件 | SHA-256 |
| --- | --- | --- |
| 文字检测 | PP-OCRv6_det_small.onnx | `090f04abcd9d9a7498bc4ebf677e4cb9bdce1fe4197ddb7e529f1ef44e1ff94f` |
| 文字识别 | PP-OCRv6_rec_small.onnx | `6f327246b50388f3c176ae304bd95767ea6dc0c9ae92153ef8cbe210b3c14884` |
| 文本方向 | ch_ppocr_mobile_v2.0_cls_mobile.onnx | `e47acedf663230f8863ff1ab0e64dd2d82b838fceb5957146dab185a89d6215c` |

## 其他主要组件

| 组件 | 来源及许可文件 |
| --- | --- |
| 推理 | [ONNX Runtime](https://github.com/microsoft/onnxruntime) 的 LICENSE 和 ThirdPartyNotices.txt 随引擎提供 |
| 图片、数据和导出 | [Pillow](https://github.com/python-pillow/Pillow)、[OpenCV](https://github.com/opencv/opencv-python)、[NumPy](https://github.com/numpy/numpy)、[openpyxl](https://openpyxl.readthedocs.io/) |
| 本机接口 | [FastAPI](https://github.com/fastapi/fastapi)、[Uvicorn](https://github.com/encode/uvicorn)、[Typer](https://github.com/fastapi/typer)、[Pydantic](https://github.com/pydantic/pydantic) |
| 网页 | [Vue](https://github.com/vuejs/core) 和 [Element Plus](https://github.com/element-plus/element-plus) 使用 MIT，图标见 [Lucide 的 ISC 和 MIT 说明](https://lucide.dev/license) |
| 桌面和安装 | [Tauri](https://github.com/tauri-apps/tauri)、[NSIS](https://nsis.sourceforge.io/License)、[Microsoft WebView2](https://developer.microsoft.com/microsoft-edge/webview2/)、[Python](https://docs.python.org/3/license.html)、[PyInstaller](https://pyinstaller.org/en/stable/license.html) |

## 分发范围

源码和 Skill ZIP 不含权重。Windows 安装包包括引擎和模型，模型声明与许可位于 `engine/_internal/rapidocr-3.10.1.dist-info/licenses/`，ONNX Runtime 声明位于 `engine/_internal/onnxruntime/`。新构建额外在 `engine/licenses/` 保存项目许可、本说明及三个前端依赖的许可文本。

本页为主要来源索引。二进制公开前还须针对实际候选包核对传递依赖、原生库、运行时与再分发条款，补齐缺少的声明。
