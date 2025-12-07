@echo off
chcp 65001 >nul
echo ========================================
echo    XÓA DATABASE - ĐĂNG KÝ LẠI
echo ========================================
echo.

echo [WARNING] Bạn sắp xóa tất cả dữ liệu đã đăng ký!
echo.
set /p confirm="Bạn có chắc chắn? (Y/N): "
if /i not "%confirm%"=="Y" (
    echo Đã hủy.
    pause
    exit /b 0
)

echo.
echo Đang xóa database...
if exist encodings.pkl del /f encodings.pkl
if exist user_mapping.json del /f user_mapping.json
if exist faces rmdir /s /q faces

echo.
echo [OK] Đã xóa database!
echo.
echo Chạy lại chương trình và đăng ký mới.
echo.
pause

