# HƯỚNG DẪN CÀI ĐẶT TRÊN WINDOWS

## 📋 YÊU CẦU

- Windows 10/11
- Python 3.8, 3.9, hoặc 3.10
- Camera (webcam hoặc camera USB)

## 🔧 CÀI ĐẶT PYTHON

1. Tải Python từ: https://www.python.org/downloads/
2. **QUAN TRỌNG**: Chọn "Add Python to PATH" khi cài
3. Chọn Python 3.10 (khuyến nghị) hoặc 3.8/3.9

## 🚀 CÀI ĐẶT CHƯƠNG TRÌNH

### Cách 1: Tự động (Khuyến nghị)

1. Double-click file `install.bat`
2. Chờ cài đặt xong (3-5 phút)
3. Done!

### Cách 2: Thủ công

Mở Command Prompt (cmd) và chạy:

```bash
pip install face-recognition
pip install opencv-python
pip install PyQt5
pip install requests
```

## ▶️ CHẠY CHƯƠNG TRÌNH

### Cách 1: File BAT

Double-click `run.bat`

### Cách 2: Command Prompt

```bash
python main.py
```

## 📝 SỬ DỤNG

1. Chương trình tự động mở camera
2. Click **Management** → Nhập password: `admin`
3. Click **Register** → Nhập tên → Xoay đầu 10 giây
4. Đăng ký người thứ 2 (tương tự)
5. Done! Tự động nhận diện

## 🔄 RESET DATABASE

Nếu muốn đăng ký lại:

1. Double-click `reset.bat`
2. Confirm (Y)
3. Chạy lại `run.bat`

## ⚠️ XỬ LÝ LỖI

### Lỗi: "python is not recognized"

→ Python chưa cài hoặc chưa add vào PATH
→ Cài lại Python, nhớ chọn "Add Python to PATH"

### Lỗi: "No module named 'face_recognition'"

→ Chưa cài thư viện
→ Chạy lại `install.bat`

### Lỗi: "Camera not found"

→ Camera bị ứng dụng khác chiếm
→ Tắt Zoom, Teams, Skype... rồi chạy lại

### Lỗi: "dlib installation failed"

**Giải pháp:**

1. Tải Visual C++ Build Tools: https://visualstudio.microsoft.com/visual-cpp-build-tools/
2. Cài "Desktop development with C++"
3. Chạy lại `install.bat`

**Hoặc dùng wheel file:**

```bash
pip install https://github.com/jloh02/dlib/releases/download/v19.24.1/dlib-19.24.1-cp310-cp310-win_amd64.whl
pip install face-recognition
```

### Lỗi: Nhận diện chậm

→ Giảm resolution camera:
Sửa `camera_simple.py` line 22-23:

```python
self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
```

## 🎯 TIPS

1. **Ánh sáng tốt** - Ngồi đối diện cửa sổ hoặc đèn
2. **Khuôn mặt rõ** - Không đeo khẩu trang, mắt kính đen
3. **Đăng ký kỹ** - Xoay đầu CHẬM và ĐẦY ĐỦ (trái-phải-lên-xuống)
4. **Camera tốt** - Webcam laptop thường tốt hơn camera USB rẻ tiền

## 📞 HỖ TRỢ

Nếu vẫn gặp lỗi, check:

1. Python version: `python --version` (nên là 3.8-3.10)
2. Pip version: `pip --version`
3. Camera working: Mở Camera app trên Windows

---

**Lưu ý:** Lần chạy đầu tiên có thể chậm do tải models (~100MB)
