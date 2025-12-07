#!/bin/bash

echo "========================================"
echo "   CHẠY PHẦN MỀM NHẬN DIỆN KHUÔN MẶT"
echo "========================================"
echo ""

python3 main.py

if [ $? -ne 0 ]; then
    echo ""
    echo "[X] Có lỗi xảy ra!"
    echo "Vui lòng đảm bảo đã cài đặt đầy đủ các thư viện."
    echo "Chạy ./install.sh để cài đặt lại."
fi

