# Windows x64 安装包

## 构建

在 Windows x64 上准备 Python 3.11、uv、Node.js 24、Rust MSVC、Visual Studio C++ Build Tools 和 Windows SDK。建议在新的隔离检出中使用 PowerShell 7。构建需要访问依赖源和 WebView2 安装器。先按[发布检查](release.md)验收，再从仓库根目录执行。

```powershell
.\scripts\build_windows.ps1
```

该脚本使用 `.local/build-env` 和锁定依赖。PyInstaller 将 CLI、静态网页及本地模型放在 `.local/packaged/pic2sheet/`。模型与声明核对通过后，Tauri 将该目录作为 `engine/` 资源，NSIS 集成 WebView2 离线安装器。输出位于 `apps/desktop/src-tauri/target/release/bundle/nsis/`。勿单独复制引擎 EXE，其运行需要同级资源。安装器按当前用户登记位置，不需要预装 Python。

## 0.1.0 开发构建历史验收

以下记录来自 Windows 10 x64 联网主机的开发构建。它们不构成对后续重新构建文件的验收。

- 实际运行打包后的 CPU 引擎，三张合成输入分别为正常、待复核、失败。当前用户安装成功，生成桌面及开始菜单快捷方式。原生窗口读回 `00123`，退出后对应子进程与监听端口消失。
- 未显式传入 CLI 时，Skill 启动器从当前用户注册表发现引擎。三张样本得到与打包引擎相同的统计及前导零。WorkBuddy 客户端未验证。
- 初次卸载移除了测试安装目录、快捷方式和路径值，保留了用户输出，但留下产品子键和 WebView 缓存。随后在独立产品标识下复测清理钩子，安装目录、所属登记及合成测试缓存均被移除，其他安装及其缓存保留。登记路径不一致时阻止卸载。等待实际卸载进程才能可靠判断退出状态。
- 已在现有安装上更新并用合成样例检查输出预览。正式升级、首次无网络安装、无 WebView2 环境和完全断网识别仍须用同一候选包在隔离系统复测。未对真实业务数据进行验收。

## GitHub 公开清单构建复验

从审核过的 80 个文件复制到独立目录，执行 `scripts/build_windows.ps1`，未复制已有依赖或项目构建产物。联网 Windows x64、uv 0.13.13、Python 3.11.18、Node 24.14、Cargo 1.101.0。锁定依赖构建成功。核对 NSIS 输入清单包含三个 OCR 模型、RapidOCR 模型声明、WebView2 离线安装器、项目与主要前端许可。打包引擎独立运行商品样例，2 正常、1 待复核，工作簿逐行一致且前导零保留。

本次未签名开发安装包为 405200365 字节，SHA-256 为 `fe2a646699ef2dfbae2e2da256fd4662f52648e3cb0e586c07348597a7b40220`。构建日志保存在本地 `.local/public-test/build.log`。构建后仅更新验收文档和任务状态。未安装此次生成的 EXE，不能用历史安装结果代替此次验收。

## 复测边界

在有快照的 Windows x64 虚拟机禁用网络，确认没有预装 Python、Pic2Sheet 和可用 WebView2。将已核对摘要的候选安装包和[合成样例](../examples/products/)传入。记录安装、打开窗口、三张图片识别、Excel 文本列、退出、重启与卸载的结果。检查当前用户的 `Software\Pic2Sheet`、WebView 缓存和快捷方式，确保原图与输出保留。另用有旧版的快照验证更新和回退。复测后恢复虚拟机快照。
