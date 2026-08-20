# ============================================================
#   音频控制器网站 - 打包构建脚本
#   作用：构建 音频控制器安装向导.exe 并输出到 website\dist\
#   依赖：主项目已构建 音频控制器.exe 和 卸载向导.exe
#        （若缺失会自动在主项目目录构建）
# ============================================================

$ErrorActionPreference = 'Stop'
# 将控制台切到 UTF-8，避免中文输出/文件名乱码
try { & chcp 65001 > $null } catch {}
$OutputEncoding = [System.Text.Encoding]::UTF8
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch {}
try { [System.Console]::InputEncoding = [System.Text.Encoding]::UTF8 } catch {}

# 切换到脚本所在目录（website/）
# 优先使用 $PSScriptRoot（PowerShell 3+），兼容 -File 调用
$scriptDir = $PSScriptRoot
if (-not $scriptDir) {
    $scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
}
if (-not $scriptDir) {
    $scriptDir = (Get-Location).Path
}
Set-Location $scriptDir
$projectRoot = (Resolve-Path "$scriptDir\..").Path

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  音频控制器网站 - 打包构建脚本" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "脚本目录 : $scriptDir"
Write-Host "主项目   : $projectRoot"
Write-Host ""

# 检查 PyInstaller
$pyi = Get-Command pyinstaller -ErrorAction SilentlyContinue
if (-not $pyi) {
    Write-Host "[错误] 未找到 pyinstaller，请先执行: pip install pyinstaller" -ForegroundColor Red
    exit 1
}
Write-Host "PyInstaller: $($pyi.Source)"
Write-Host ""

# 1. 检查/构建主程序 EXE
$mainExe = Join-Path $projectRoot "dist\音频控制器.exe"
if (-not (Test-Path $mainExe)) {
    Write-Host "[1/6] 主程序未构建，正在构建 音频控制器.exe ..." -ForegroundColor Yellow
    Push-Location $projectRoot
    try { pyinstaller "音频控制器.spec" --noconfirm }
    finally { Pop-Location }
    if (-not (Test-Path $mainExe)) {
        Write-Host "[错误] 主程序构建失败：$mainExe" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "[1/6] 主程序已就绪: $mainExe" -ForegroundColor Green
}

# 2. 检查/构建卸载向导 EXE
$uninstExe = Join-Path $projectRoot "dist\卸载向导.exe"
if (-not (Test-Path $uninstExe)) {
    Write-Host "[2/6] 卸载向导未构建，正在构建 卸载向导.exe ..." -ForegroundColor Yellow
    Push-Location $projectRoot
    try { pyinstaller "卸载向导.spec" --noconfirm }
    finally { Pop-Location }
    if (-not (Test-Path $uninstExe)) {
        Write-Host "[错误] 卸载向导构建失败：$uninstExe" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "[2/6] 卸载向导已就绪: $uninstExe" -ForegroundColor Green
}

# 3. 清理旧构建产物
Write-Host "[3/6] 清理旧构建产物..." -ForegroundColor Yellow
if (Test-Path "$scriptDir\build") { Remove-Item "$scriptDir\build" -Recurse -Force }
if (Test-Path "$scriptDir\dist") { Remove-Item "$scriptDir\dist" -Recurse -Force }

# 4. 构建安装向导（spec 中 datas 通过 ../dist/ 引用主项目产物）
Write-Host "[4/6] 使用 PyInstaller 构建安装向导..." -ForegroundColor Yellow
pyinstaller "音频控制器安装向导.spec" --noconfirm
if ($LASTEXITCODE -ne 0) {
    Write-Host "[错误] 安装向导构建失败 (exit code $LASTEXITCODE)" -ForegroundColor Red
    exit 1
}

# 5. 重命名为英文文件名（避免 Netlify 中文 URL 编码问题）
$cnFile = Join-Path $scriptDir "dist\音频控制器安装向导.exe"
$enFile = Join-Path $scriptDir "dist\audio-controller-setup.exe"
if (Test-Path $cnFile) {
    Move-Item $cnFile $enFile -Force
    Write-Host "[5/6] 重命名为英文文件名: audio-controller-setup.exe" -ForegroundColor Yellow
}

# 6. 输出结果
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  构建结果" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
if (Test-Path $enFile) {
    $sizeMB = (Get-Item $enFile).Length / 1MB
    Write-Host ("安装包:   {0}" -f $enFile)
    Write-Host ("文件大小: {0:N2} MB" -f $sizeMB)
} else {
    Write-Host "[警告] 未找到预期输出: $enFile" -ForegroundColor Red
}
Write-Host ""
Write-Host "部署到 Netlify 时请上传以下内容:" -ForegroundColor Cyan
Write-Host "  - website\index.html"
Write-Host "  - website\dist\audio-controller-setup.exe"
Write-Host "  - website\netlify.toml（自动配置 headers）"
Write-Host "  - website\_headers（兜底配置）"
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
