$ErrorActionPreference = 'Stop'
$p2sRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $p2sRoot
if (-not (Get-Command cargo -ErrorAction SilentlyContinue)) { throw '缺少 Rust 和 Cargo，请安装 Windows MSVC 工具链。' }
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) { throw '缺少 uv。' }
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) { throw '缺少 Node 和 npm。' }
$p2sVswhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio/Installer/vswhere.exe'
if (-not (Test-Path -LiteralPath $p2sVswhere)) { throw '缺少 Visual Studio C++ Build Tools 和 Windows SDK。' }
$p2sVs = & $p2sVswhere -latest -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
if (-not $p2sVs) { throw '未找到 MSVC x64 编译工具。' }
$env:UV_PROJECT_ENVIRONMENT = '.local/build-env'
uv sync --locked
if ($LASTEXITCODE -ne 0) { throw 'Python 依赖准备失败' }
npm --prefix apps/web ci
if ($LASTEXITCODE -ne 0) { throw '网页依赖准备失败' }
npm --prefix apps/web run build
if ($LASTEXITCODE -ne 0) { throw '网页构建失败' }
npm --prefix apps/desktop ci
if ($LASTEXITCODE -ne 0) { throw '桌面依赖准备失败' }
$p2sPython = Join-Path $p2sRoot '.local/build-env/Scripts/python.exe'
$p2sWeb = (Join-Path $p2sRoot 'apps/web/dist') + ';web/dist'
& $p2sPython -m PyInstaller --noconfirm --clean --onedir --name pic2sheet --distpath .local/packaged --workpath .local/pybuild --specpath .local --collect-all rapidocr --collect-all omegaconf --collect-all uvicorn --collect-all onnxruntime --add-data $p2sWeb scripts/frozen_entry.py
if ($LASTEXITCODE -ne 0) { throw 'OCR 引擎打包失败' }
& $p2sPython scripts/check_models.py .local/packaged/pic2sheet/_internal
if ($LASTEXITCODE -ne 0) { throw '模型或许可文件检查失败' }
$noticeDir = Join-Path $p2sRoot '.local/packaged/pic2sheet/licenses'
New-Item -ItemType Directory -Force -Path $noticeDir | Out-Null
Copy-Item -LiteralPath 'LICENSE','THIRD_PARTY_NOTICES.md' -Destination $noticeDir
foreach ($package in 'vue','element-plus','lucide-vue-next') {
    Copy-Item -LiteralPath "apps/web/node_modules/$package/LICENSE" -Destination (Join-Path $noticeDir "$package-LICENSE.txt")
}
Push-Location (Join-Path $p2sRoot 'apps/desktop')
try {
    & .\node_modules\.bin\tauri.cmd build -- --locked
    if ($LASTEXITCODE -ne 0) { throw 'Windows 安装程序构建失败' }
} finally { Pop-Location }
