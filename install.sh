#!/bin/bash

echo "========================================"
echo "   CÀI ĐẶT PHẦN MỀM NHẬN DIỆN KHUÔN MẶT"
echo "========================================"
echo ""

echo "[1/3] Kiểm tra Python..."
if ! command -v python3 &> /dev/null
then
    echo "[X] Lỗi: Chưa cài Python!"
    echo "Vui lòng cài đặt Python 3.8 hoặc 3.9"
    echo ""
    echo "Ubuntu/Debian:"
    echo "  sudo apt update"
    echo "  sudo apt install python3 python3-pip python3-dev"
    echo ""
    echo "macOS:"
    echo "  brew install python3"
    exit 1
fi

python3 --version
echo "[OK] Python đã được cài đặt!"
echo ""

echo "[2/3] Cài đặt dependencies hệ thống..."
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "Đang cài đặt cho Linux..."
    sudo apt update
    sudo apt install -y cmake libopenblas-dev liblapack-dev libx11-dev
elif [[ "$OSTYPE" == "darwin"* ]]; then
    echo "Đang cài đặt cho macOS..."
    if ! command -v brew &> /dev/null
    then
        echo "[!] Cần cài Homebrew trước"
        echo "Chạy: /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
        exit 1
    fi
    brew install cmake
fi

echo ""
echo "[3/5] Cài đặt thư viện cơ bản..."
pip3 install --upgrade pip
pip3 install opencv-python==4.8.1.78
pip3 install numpy==1.24.3
pip3 install PyQt5==5.15.10

echo ""
echo "[4/5] Đang cài PyTorch (QUAN TRỌNG - có thể mất vài phút)..."
pip3 install torch==2.1.0 torchvision==0.16.0 --index-url https://download.pytorch.org/whl/cpu

echo ""
echo "Đang cài TensorFlow..."
pip3 install tensorflow==2.15.0

echo ""
echo "Đang cài DeepFace và YOLO..."
pip3 install deepface==0.0.79
pip3 install ultralytics==8.0.228
pip3 install pillow==10.1.0
pip3 install pandas
pip3 install mtcnn

echo ""
echo "[5/5] Kiểm tra cài đặt..."
python3 -c "import cv2; import deepface; import ultralytics; import PyQt5; print('[OK] Tất cả thư viện đã được cài đặt!')"

if [ $? -eq 0 ]; then
    echo ""
    echo "========================================"
    echo "    CÀI ĐẶT THÀNH CÔNG!"
    echo "========================================"
    echo ""
    echo "[!] LƯU Ý: Lần chạy đầu tiên sẽ tải YOLO + DeepFace models"
    echo "    Quá trình này mất khoảng 1-2 phút."
    echo ""
    echo "Chạy ứng dụng bằng lệnh: python3 main.py"
    echo ""
    read -p "Nhấn Enter để chạy ngay..."
    python3 main.py
else
    echo "[X] Có lỗi xảy ra! Vui lòng kiểm tra lại."
    exit 1
fi

