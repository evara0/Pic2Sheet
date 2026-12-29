# Windows 工作台

## 使用安装测试版

从 [v0.1.0-beta.1 发布页](https://github.com/evara0/Pic2Sheet/releases/tag/v0.1.0-beta.1) 下载 Windows x64 安装包及 `SHA256SUMS.txt`。安装包未签名，核对 SHA-256 后双击 `Pic2Sheet_0.1.0_x64-setup.exe`，按提示为当前用户安装，从开始菜单打开 Pic2Sheet。使用桌面版无需另装 Python、Node 或手动启动服务。建议先用[三张合成样例](../examples/products/)检查结果。更新前先下载结果、导出模板并关闭窗口。卸载可从 Windows 设置中的应用列表操作。

严格断网首次安装仍待验证。安装测试范围与已知限制见[安装记录](windows-installer-development.md)。

## 从源码运行网页工作台

先在项目根目录准备 Python 3.11、uv 和 Node 24。首次准备依赖需要网络。下列命令均在仓库根目录执行。

```powershell
uv sync --locked
npm --prefix apps/web ci
npm --prefix apps/web test
npm --prefix apps/web run build
.\.venv\Scripts\pic2sheet.exe serve
```

打开 http://127.0.0.1:8765/ 。保持终端运行，用 Ctrl+C 关闭。前端以构建目录挂载，修改前端后请重新构建并刷新；首次启动服务前请先完成构建。只接受本机同源请求，不能改用 localhost 或双击 index.html。

## 手工验证

1. 默认模板来自 `templates/equipment/serial.p2s.json`。导入一张含「编号 00123」的图片、一张无标签图和一张损坏的 JPG。可拖入多张或反复选择，不可重名。
2. 在右侧编辑列名。定位词每行一个，优先取同一文字块中标签后的值，再找同行右侧。点上箭头调整顺序，以底部表头确认。内置的来源图片、状态和原因三列由引擎自动追加。
3. 导出模板，再导入该 JSON。确认列顺序、必填状态和定位词保持一致。也可以用 CLI 读取该文件。导入 XLSX 时只用第一个工作表的第一行生成字段，勾选必填并调整定位词后导出 JSON。两种模板均限 4 MiB。
4. 点击「开始识别」，保持页面开启。完成后检查统计，再点「下载 Excel」。核对编号为文本且保留前导零，缺少必填项显示待复核，坏图显示失败。更改字段会清除旧的下载按钮，请先下载再继续编辑。

V0.1 限制为一图一行、小批同步。仅支持 JPG、PNG、BMP、WebP、TIFF，单张至多 20 MiB、2500 万像素，每批至多 200 张且总计不超过 200 MiB。刷新后需要重新选择图片和模板。

## 可选 Tauri 2 开发窗口

Windows 需 WebView2、Rust stable MSVC、Visual Studio C++ Build Tools 和 Windows SDK。先按[构建说明](windows-installer-development.md)生成本地引擎和网页资源，再运行以下命令。

```powershell
npm --prefix apps/desktop ci
npm --prefix apps/desktop run info
npm --prefix apps/desktop run dev
```

窗口从资源目录的 `engine` 启动独立进程，使用动态分配的回环端口，退出时结束该进程。网页开发服务使用独立端口，可单独运行。
