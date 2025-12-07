@echo off
chcp 65001 >nul
echo ========================================
echo    CÀI ĐẶT - NHẬN DIỆN KHUÔN MẶT
echo ========================================
echo.

echo [1/2] Kiểm tra Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo [X] Lỗi: Chưa cài Python!
    echo Vui lòng cài Python 3.8-3.10 từ: https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)
python --version
echo [OK] Python đã được cài đặt!
echo.

echo [2/2] Cài đặt thư viện...

echo.
echo [A] Cài dlib (Windows require .whl)...
pip install dlib-19.22.99-cp310-cp310-win_amd64.whl
if errorlevel 1 (
    echo [X] Không thể cài dlib! Kiểm tra file .whl có nằm cùng thư mục chưa.
    pause
    exit /b 1
)

echo.
echo [B] Cài face-recognition...
pip install face-recognition

echo.
echo Đang cài opencv-python...
pip install opencv-python

echo.
echo Đang cài PyQt5...
pip install PyQt5

echo.
echo Đang cài requests...
pip install requests

echo.
echo [CHECK] Kiểm tra cài đặt...
python -c "import dlib; import face_recognition; import cv2; import PyQt5; import requests; print('[OK] Tất cả thư viện đã được cài đặt!')"

if errorlevel 1 (
    echo.
    echo [X] Có lỗi xảy ra!
    pause
    exit /b 1
)

echo.
echo ========================================
echo    CÀI ĐẶT THÀNH CÔNG!
echo ========================================
echo.
echo Chạy ứng dụng bằng lệnh: python main.py
echo Hoặc chạy file: run.bat
echo.
pause
