# 🌐 Web Dashboard - Hướng Dẫn Sử Dụng

## 📋 Tổng Quan

Web Dashboard cho phép bạn:
- ✅ Xem người đang hoạt động (real-time)
- ✅ Xem trạng thái tất cả thiết bị
- ✅ Xem lịch sử ra/vào của từng người
- ✅ Xem dữ liệu cảm biến (nhiệt độ, mưa, gas)
- ✅ Giao diện đẹp, hiện đại, responsive

## 📁 Cấu Trúc

```
web/
├── index.html           # Giao diện chính
├── style.css            # CSS styling (gradient đẹp)
├── app.js               # JavaScript (kết nối Firebase)
└── firebase_config.json # Config Firebase (tham khảo)
```

## 🚀 Cách Sử Dụng

### Bước 1: Cấu Hình Firebase URL

Mở file `web/app.js`, dòng 2, thay đổi URL Firebase của bạn:

```javascript
const FIREBASE_URL = "https://smarthome-8348f-default-rtdb.firebaseio.com";
```

👉 **Lấy URL ở đâu?**
- Mở `firebase_config.json` ở thư mục gốc
- Copy `database_url`
- Paste vào `web/app.js` dòng 2

### Bước 2: Mở Web Dashboard

**Cách 1: Mở trực tiếp file HTML**
```
Double-click vào web/index.html
```

**Cách 2: Dùng Live Server (Khuyến nghị)**

Nếu bạn dùng VS Code:
1. Cài extension "Live Server"
2. Right-click vào `web/index.html`
3. Chọn "Open with Live Server"
4. Web tự động mở tại `http://127.0.0.1:5500/web/`

**Cách 3: Python HTTP Server**
```bash
cd web
python -m http.server 8000
```
Mở browser: `http://localhost:8000`

### Bước 3: Xem Dashboard

Dashboard sẽ tự động cập nhật mỗi giây (real-time).

## 📊 Chức Năng

### 1. 👤 Người Đang Hoạt Động

Hiển thị người hiện đang được camera nhận diện:
- **Có người**: Hiển thị tên + user_id, màu xanh lá
- **Không có ai**: Màu tím, text "Không có ai"

### 2. 🔌 Thiết Bị

Hiển thị trạng thái thiết bị theo phòng:

**Phòng Khách:**
- 💡 Đèn

**Phòng Ngủ 1:**
- 💡 Đèn
- 🌀 Quạt

**Phòng Ngủ 2:**
- 💡 Đèn
- ❄️ Điều hòa
- 🌡️ Nhiệt độ (°C)

**Cửa & Mái:**
- 🚪 Cửa (Mở/Đóng)
- 🌂 Mái (Mở/Đóng)

**Cảm Biến:**
- ☔ Mưa
- 💨 Khí Gas
- 🔔 Chuông

### 3. 📅 Lịch Sử Ra/Vào

Hiển thị 10 log mới nhất của mỗi người:
- ✅ **Check-IN** (Vào): Màu xanh lá
- 🚪 **Check-OUT** (Ra): Màu đỏ
- Thời gian chi tiết

## ⚙️ Tính Năng Nâng Cao

### 1. Điều Khiển Thiết Bị Từ Web ✅ ĐÃ BẬT

**Web giờ có thể điều khiển thiết bị!**

Khi bạn click toggle switch trên web:
```
Web → Ghi Firebase → ESP32 đọc → Điều khiển thiết bị
```

**Các thiết bị có thể điều khiển:**
- 💡 Đèn Phòng Khách
- 💡 Đèn Phòng Ngủ 1
- 🌀 Quạt Phòng Ngủ 1
- 💡 Đèn Phòng Ngủ 2
- ❄️ Điều Hòa Phòng Ngủ 2

**Lưu ý:**
- ESP32 đọc device states mỗi 0.8 giây
- Độ trễ: ~1 giây từ web đến thiết bị
- Cửa & Mái: Chỉ xem, không điều khiển (do logic auto)

### 2. Thay Đổi Tần Suất Cập Nhật

Mặc định: 1 giây/lần

Để thay đổi, mở `web/app.js`, dòng 17:

```javascript
setInterval(() => {
    updateAllData();
}, 1000);  // 1000 = 1 giây, 2000 = 2 giây
```

### 3. Thay Đổi Số Lượng Log Hiển Thị

Mặc định: 10 logs gần nhất

Để thay đổi, mở `web/app.js`, dòng 213:

```javascript
const logs = Object.values(logsData.user01).reverse().slice(0, 10);
//                                                             ^^
//                                                    Thay số này
```

## 🎨 Giao Diện

- **Màu chủ đạo**: Gradient tím - xanh (#667eea → #764ba2)
- **Font**: Segoe UI (Windows native)
- **Responsive**: Tự động adapt mobile/tablet/desktop
- **Animation**: Pulse effect cho connection status
- **Shadow**: Material Design style

## 📱 Responsive Design

Web tự động điều chỉnh:
- **Desktop (> 1024px)**: 2 cột (Devices | Logs)
- **Tablet/Mobile (< 1024px)**: 1 cột (Stack)

## 🔧 Troubleshooting

### ❌ "Mất kết nối"

**Nguyên nhân:**
- Firebase URL sai
- Không có internet
- Firebase database chưa setup

**Giải pháp:**
1. Kiểm tra Firebase URL trong `app.js`
2. Kiểm tra internet
3. Kiểm tra Firebase Console → Database

### ❌ "Không có dữ liệu"

**Nguyên nhân:**
- ESP32 chưa chạy
- Camera app chưa chạy
- Chưa có người check-in

**Giải pháp:**
1. Chạy camera app: `python main.py`
2. Đăng ký ít nhất 1 người
3. Để camera nhận diện

### ❌ Toggle Switch không hoạt động

**Đây là tính năng dự kiến** - hiện tại web chỉ **READ-ONLY**.

Nếu muốn điều khiển, xem **Tính Năng Nâng Cao** → **Điều Khiển Thiết Bị**.

## 📊 Cấu Trúc Dữ Liệu Firebase

```json
{
  "active_user": {
    "name": "user01",
    "timestamp": 1234567890,
    "updated_by": "camera"
  },
  
  "devices": {
    "phong_khach": {
      "den": true
    },
    "phong_ngu_1": {
      "den": true,
      "quat": false
    },
    "phong_ngu_2": {
      "den": false,
      "dieu_hoa": true,
      "nhiet_do": 28.5
    },
    "cua": 180,
    "mai": 90,
    "cam_bien": {
      "mua": false,
      "gas": 500,
      "chuong": false
    }
  },
  
  "attendance_logs": {
    "user01": {
      "key1": {
        "user_id": "user01",
        "person_name": "QUAN",
        "type": "check_in",
        "timestamp": 1234567890,
        "time_str": "2024-12-07 10:30:00"
      }
    }
  },
  
  "user_mapping": {
    "mapping": {
      "QUAN": "user01",
      "NGUOI_2": "user02"
    }
  }
}
```

## 🎯 Các Tính Năng Đã Implement

- ✅ Real-time updates (1s)
- ✅ Connection status indicator
- ✅ Active user display
- ✅ Device status display (all rooms)
- ✅ Sensor data display
- ✅ Attendance logs (10 latest)
- ✅ User mapping (name → user01/user02)
- ✅ Responsive design
- ✅ Beautiful gradient UI
- ✅ Scroll optimization
- ✅ Error handling

## 📝 Ghi Chú

- Web hoàn toàn **KHÔNG CẦN SERVER**
- Chỉ cần mở file HTML là chạy
- Dữ liệu lấy trực tiếp từ Firebase REST API
- Không cần install dependencies
- Hoạt động trên mọi browser hiện đại

## 🔐 Bảo Mật

**⚠️ LƯU Ý QUAN TRỌNG:**

Web này dùng Firebase REST API không authentication. Để bảo mật:

1. **Giới hạn IP trong Firebase Console:**
   - Firebase Console → Database → Rules
   - Thêm IP whitelist

2. **Chỉ dùng trong mạng LAN:**
   - Không public ra internet
   - Chỉ dùng trong nhà

3. **Firebase Rules mẫu (Read-only cho web):**
```json
{
  "rules": {
    ".read": true,
    ".write": false,
    "devices": {
      ".write": true
    },
    "active_user": {
      ".write": true
    },
    "attendance_logs": {
      ".write": true
    }
  }
}
```

---

## 📞 Support

Nếu có vấn đề, check:
1. Console log (F12 trong browser)
2. Firebase URL đúng chưa
3. ESP32 và Camera app đang chạy chưa

**Version:** 1.0  
**Tech Stack:** HTML5 + CSS3 + Vanilla JavaScript + Firebase REST API

---

**Enjoy your Smart Home! 🏠✨**

