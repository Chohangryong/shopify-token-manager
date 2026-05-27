@echo off
echo === Shopify Token Manager - Windows EXE 빌드 ===
echo.

pip install pyinstaller requests
if errorlevel 1 (
    echo [오류] pip install 실패. Python이 설치되어 있는지 확인하세요.
    pause
    exit /b 1
)

echo.
echo 빌드 중...
pyinstaller --onefile --windowed --name "ShopifyTokenManager" --clean main.py

if errorlevel 1 (
    echo [오류] 빌드 실패
    pause
    exit /b 1
)

echo.
echo === 빌드 완료 ===
echo 실행 파일: dist\ShopifyTokenManager.exe
echo.
pause
