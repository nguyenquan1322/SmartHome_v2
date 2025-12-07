#!/bin/bash

echo "======================================"
echo "  XÓA FILE THỪA - CHỈ GIỮ CẦN THIẾT"
echo "======================================"
echo ""

# Xóa file code cũ (DeepFace)
echo "[1/5] Xóa code cũ (DeepFace)..."
rm -f face_recognize.py
rm -f face_register.py
rm -f camera.py
echo "✅ Đã xóa code DeepFace"

# Xóa file dlib version (không dùng)
echo "[2/5] Xóa dlib version (không dùng)..."
rm -f face_recognize_dlib.py
rm -f face_register_dlib.py
echo "✅ Đã xóa dlib version"

# Xóa markdown cũ
echo "[3/5] Xóa markdown cũ..."
rm -f FIX_ACCURACY.md
rm -f FIX_VOTING.md
rm -f FIX_WALL_DETECTION.md
rm -f FIX_LOG.md
rm -f SWITCH_TO_DLIB.md
rm -f FIXED.md
echo "✅ Đã xóa markdown cũ"

# Xóa script không dùng
echo "[4/5] Xóa script không dùng..."
rm -f switch_to_dlib.sh
rm -f reset_database.bat
rm -f reset.bat
rm -f run.bat
rm -f build_exe.bat
rm -f install.bat
rm -f FaceRecognition.spec
echo "✅ Đã xóa script không dùng"

# Xóa data cũ
echo "[5/5] Xóa data cũ..."
rm -f encodings_deepface.pkl
rm -f encodings_dlib.pkl
rm -rf faces/
rm -rf faces_dlib/
rm -rf backup_deepface/
rm -f test_accuracy.py
echo "✅ Đã xóa data cũ"

echo ""
echo "======================================"
echo "  HOÀN TẤT!"
echo "======================================"
echo ""
echo "📁 Files còn lại (CẦN THIẾT):"
ls -1 *.py *.sh *.md *.json 2>/dev/null | grep -v "__pycache__"
echo ""
echo "✅ Đã dọn dẹp xong!"
echo "✅ Chỉ còn file cần thiết!"

