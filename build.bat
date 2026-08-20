@echo off
REM ============================================================
REM   音频控制器网站 - 打包构建入口
REM   双击运行即可：调用 build.ps1 完成 installer 打包
REM ============================================================
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0build.ps1"
echo.
pause
