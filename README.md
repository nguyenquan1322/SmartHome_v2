# Smart Home - Face Recognition System

Hệ thống nhận diện khuôn mặt đơn giản với face_recognition + OpenCV + Firebase

## 📁 Cấu trúc

```
SmartHome/
├── main.py                      # Chương trình chính (UI)
├── face_recognize_simple.py     # Nhận diện (110 dòng)
├── face_register_simple.py      # Đăng ký (100 dòng)
├── camera_simple.py             # Camera (40 dòng)
├── user_mapping.py              # Map user01/user02
├── firebase_controller.py       # Firebase integration + Check-in/out
├── firebase_config.json         # Firebase URL
├── requirements.txt             # Dependencies
├── install.sh / install.bat     # Cài đặt (Linux/Windows)
├── run.sh / run.bat             # Chạy (Linux/Windows)
├── reset.bat                    # Reset database (Windows)
└── web/                         # 🌐 Web Dashboard
    ├── index.html               # Giao diện chính
    ├── style.css                # CSS styling
    ├── app.js                   # JavaScript (Firebase)
    └── WEB_GUIDE.md             # Hướng dẫn web
```

## 🚀 Cài đặt

### Linux / macOS

```bash
# Cài dependencies
./install.sh

# Hoặc thủ công:
pip3 install face-recognition opencv-python PyQt5

# Chạy
python3 main.py
```

### Windows

```bash
# Cài dependencies (chạy 1 lần)
install.bat

# Chạy chương trình
run.bat

# Hoặc thủ công:
python main.py
```

## 📝 Sử dụng

1. **Mở chương trình** → Camera tự động mở
2. **Management** → password: `admin`
3. **Register** → Nhập tên → Xoay đầu 10 giây
4. Đăng ký người thứ 2
5. Done! Tự động nhận diện

## ⚙️ Cấu hình

### Tolerance (độ chặt nhận diện)

`face_recognize_simple.py` line 8:

```python
tolerance=0.45  # 0.4=strict, 0.45=balanced, 0.5=loose
```

### Voting (chống nhảy lung tung)

`face_recognize_simple.py` line 16-17:

```python
self.history_size = 5   # Lưu 5 frames
self.min_votes = 3      # Cần 3/5 votes
```

## 🔥 Firebase Integration

Xem `ESP32_FIREBASE_GUIDE.md` để tích hợp ESP32

## 🌐 Web Dashboard

Xem `web/WEB_GUIDE.md` để sử dụng web dashboard:
- Xem trạng thái thiết bị real-time
- Xem lịch sử ra/vào
- Giao diện đẹp, hiện đại
- Không cần cài đặt, chỉ mở file HTML

## 📊 Specs

- **Code**: 250 dòng (vs 1,538 dòng DeepFace)
- **Tốc độ**: 30 FPS
- **RAM**: 500MB
- **Chính xác**: 95%+

## 🎯 Tính năng

- ✅ Nhận diện 2 người
- ✅ Voting system (chống nhảy)
- ✅ Firebase ready
- ✅ User mapping (user01/user02)
- ✅ Không nhận tường/vật thể
- ✅ **Check-in/Check-out tự động** (quét vào/ra)
- ✅ **Web Dashboard** (xem real-time + lịch sử)

---

**Version:** Simple & Clean  
**Tech:** face_recognition + OpenCV + PyQt5
