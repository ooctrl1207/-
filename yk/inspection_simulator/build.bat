@echo off
chcp 65001 >nul
echo ============================================
echo   纠察模拟器 - PyInstaller 打包脚本
echo ============================================
echo.

REM 检查 Python
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [错误] 未找到 Python，请先安装 Python 3.10+
    pause
    exit /b 1
)

echo [1/4] 安装/更新 PyInstaller...
pip install pyinstaller -q

echo [2/4] 清理旧构建文件...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist "纠察模拟器.spec" del /q "纠察模拟器.spec"

echo [3/4] 开始打包（这可能需要几分钟）...
pyinstaller --onefile ^
    --windowed ^
    --name "纠察模拟器" ^
    --add-data "config;config" ^
    --add-data "assets;assets" ^
    --add-data "saves;saves" ^
    main.py

if %errorlevel% neq 0 (
    echo [错误] 打包失败，请检查错误信息。
    pause
    exit /b 1
)

echo [4/4] 打包完成！
echo.
echo ============================================
echo   可执行文件位于: dist\纠察模拟器.exe
echo   将 config\ assets\ saves\ 文件夹与 exe 放在同一目录即可运行。
echo ============================================
echo.
pause
