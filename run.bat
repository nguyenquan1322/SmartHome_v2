@echo off
chcp 65001 >nul
echo ========================================
echo    NHẬN DIỆN KHUÔN MẶT - SMART HOME
echo ========================================
echo.

python main.py

if errorlevel 1 (
    echo.
    echo [X] Có lỗi xảy ra!
    echo Vui lòng đảm bảo đã cài đặt đầy đủ các thư viện.
    echo Chạy install.bat để cài đặt lại.
    echo.
    pause
)

