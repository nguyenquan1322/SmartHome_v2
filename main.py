"""
HỆ THỐNG NHẬN DIỆN KHUÔN MẶT - SIMPLE VERSION
- Camera tự động mở
- Tự động nhận diện (face_recognition + OpenCV)
- UI đơn giản
- Quản lý khuôn mặt (password: admin)
"""

import sys
import cv2
import numpy as np
import time
import os
import shutil
from datetime import datetime
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QMessageBox, QDialog, QListWidget,
    QListWidgetItem, QDialogButtonBox, QComboBox
)
from PyQt5.QtCore import QTimer, Qt, pyqtSignal, QThread
from PyQt5.QtGui import QImage, QPixmap, QFont

from camera_simple import CameraManager
from face_register_simple import FaceRegister
from face_recognize_simple import FaceRecognizer
from user_mapping import UserMapping

# Firebase integration (optional)
try:
    from firebase_controller import FirebaseController
    FIREBASE_AVAILABLE = True
except ImportError:
    FIREBASE_AVAILABLE = False
    print("[INFO] Firebase not available. Install: pip install requests")


class CameraSelectionDialog(QDialog):
    """Dialog chọn camera"""
    def __init__(self, camera_manager, parent=None):
        super().__init__(parent)
        self.camera_manager = camera_manager
        self.selected_camera = None
        self.setWindowTitle("Chọn Camera")
        self.setFixedSize(450, 300)
        self.setStyleSheet("""
            QDialog {
                background-color: #1a1a1a;
            }
            QLabel {
                color: white;
                font-size: 14px;
            }
            QComboBox {
                padding: 10px;
                border: 2px solid #444;
                border-radius: 8px;
                background-color: #2b2b2b;
                color: white;
                font-size: 14px;
            }
            QComboBox:hover {
                border: 2px solid #0066cc;
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox QAbstractItemView {
                background-color: #2b2b2b;
                color: white;
                selection-background-color: #0066cc;
                border: 1px solid #444;
            }
            QPushButton {
                background-color: #0066cc;
                color: white;
                padding: 10px 24px;
                border-radius: 8px;
                border: none;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0052a3;
            }
            QPushButton:pressed {
                background-color: #004499;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(20)
        
        # Title
        title = QLabel("📷 Chọn Camera")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setStyleSheet("color: #00d4ff; padding: 10px;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Info label
        info_label = QLabel("Chọn camera bạn muốn sử dụng:")
        info_label.setStyleSheet("color: #aaa; padding: 5px;")
        layout.addWidget(info_label)
        
        # Camera combo box
        self.camera_combo = QComboBox()
        self.camera_combo.setFont(QFont("Segoe UI", 12))
        
        # Tìm tất cả camera
        cameras = self.camera_manager.detect_available_cameras(max_cameras=10)
        
        if not cameras:
            self.camera_combo.addItem("❌ Không tìm thấy camera nào", -1)
            self.camera_combo.setEnabled(False)
        else:
            for cam_id in cameras:
                try:
                    info = self.camera_manager.get_camera_info(cam_id)
                    if cam_id == 0:
                        self.camera_combo.addItem(f"📹 Camera {cam_id} (Mặc định) - {info}", cam_id)
                    else:
                        self.camera_combo.addItem(f"📹 Camera {cam_id} - {info}", cam_id)
                except:
                    if cam_id == 0:
                        self.camera_combo.addItem(f"📹 Camera {cam_id} (Mặc định)", cam_id)
                    else:
                        self.camera_combo.addItem(f"📹 Camera {cam_id}", cam_id)
        
        layout.addWidget(self.camera_combo)
        
        # Note
        note_label = QLabel("💡 Tip: Camera ngoài thường có số cao hơn (Camera 1, 2, 3...)")
        note_label.setStyleSheet("color: #888; font-size: 11px; padding: 5px;")
        note_label.setWordWrap(True)
        layout.addWidget(note_label)
        
        layout.addStretch()
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        cancel_btn = QPushButton("Hủy")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #666;
            }
            QPushButton:hover {
                background-color: #777;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        ok_btn = QPushButton("Chọn")
        ok_btn.clicked.connect(self.accept)
        btn_layout.addWidget(ok_btn)
        
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
    
    def get_selected_camera(self):
        """Lấy camera đã chọn"""
        if self.camera_combo.currentData() is not None:
            return self.camera_combo.currentData()
        return 0


class PasswordDialog(QDialog):
    """Dialog nhập mật khẩu"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Admin Access")
        self.setFixedSize(350, 150)
        self.setStyleSheet("""
            QDialog {
                background-color: #1a1a1a;
            }
            QLabel {
                color: white;
                font-size: 14px;
            }
            QLineEdit {
                padding: 8px;
                border: 2px solid #444;
                border-radius: 5px;
                background-color: #2b2b2b;
                color: white;
                font-size: 14px;
            }
            QPushButton {
                background-color: #0066cc;
                color: white;
                padding: 8px 20px;
                border-radius: 5px;
                border: none;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #0052a3;
            }
        """)
        
        layout = QVBoxLayout()
        
        label = QLabel("Enter Admin Password:")
        layout.addWidget(label)
        
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.returnPressed.connect(self.accept)
        layout.addWidget(self.password_input)
        
        btn_layout = QHBoxLayout()
        btn = QPushButton("Login")
        btn.clicked.connect(self.accept)
        btn_layout.addWidget(btn)
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
        self.password_input.setFocus()
    
    def get_password(self):
        return self.password_input.text()


class FaceRegistrationThread(QThread):
    """Thread đăng ký khuôn mặt"""
    progress_update = pyqtSignal(int, int, object, object, str)
    finished = pyqtSignal(bool, str)
    
    def __init__(self, face_register, name, camera_manager, cancel_flag):
        super().__init__()
        self.face_register = face_register
        self.name = name
        self.camera_manager = camera_manager
        self.cancel_flag = cancel_flag
    
    def run(self):
        def callback(current, total, frame, location, message=""):
            self.progress_update.emit(current, total, frame, location, message)
        
        success, message = self.face_register.train_face_continuous(
            self.name, 
            self.camera_manager, 
            callback,
            self.cancel_flag
        )
        
        self.finished.emit(success, message)


class ManagementDialog(QDialog):
    """Dialog quản lý khuôn mặt"""
    registration_started = pyqtSignal(str)  # Signal khi bắt đầu đăng ký
    registration_finished = pyqtSignal(bool, str)  # Signal khi hoàn thành
    
    def __init__(self, face_register, parent=None):
        super().__init__(parent)
        self.face_register = face_register
        self.registration_name = None
        self.setWindowTitle("Face Management")
        self.setFixedSize(500, 600)
        self.setStyleSheet("""
            QDialog {
                background-color: #1a1a1a;
            }
            QLabel {
                color: white;
                font-size: 14px;
            }
            QLineEdit {
                padding: 8px;
                border: 2px solid #444;
                border-radius: 5px;
                background-color: #2b2b2b;
                color: white;
                font-size: 14px;
            }
            QPushButton {
                background-color: #0066cc;
                color: white;
                padding: 8px 20px;
                border-radius: 5px;
                border: none;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #0052a3;
            }
            QPushButton#deleteBtn {
                background-color: #cc0000;
            }
            QPushButton#deleteBtn:hover {
                background-color: #a30000;
            }
            QListWidget {
                background-color: #2b2b2b;
                border: 2px solid #444;
                border-radius: 5px;
                color: white;
                font-size: 14px;
                padding: 5px;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # Title
        title = QLabel("Face Management")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Register section
        register_layout = QHBoxLayout()
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter name to register...")
        register_layout.addWidget(self.name_input)
        
        self.register_btn = QPushButton("Register")
        self.register_btn.clicked.connect(self.start_registration)
        register_layout.addWidget(self.register_btn)
        layout.addLayout(register_layout)
        
        # Cancel button (hidden initially)
        self.cancel_btn = QPushButton("❌ Cancel")
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #cc0000;
                color: white;
                padding: 8px 20px;
                border-radius: 5px;
                border: none;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #a30000;
            }
        """)
        self.cancel_btn.hide()
        layout.addWidget(self.cancel_btn)
        
        # List of registered faces
        list_label = QLabel("Registered Faces:")
        layout.addWidget(list_label)
        
        self.face_list = QListWidget()
        layout.addWidget(self.face_list)
        
        # Delete button
        delete_layout = QHBoxLayout()
        self.delete_btn = QPushButton("Delete Selected")
        self.delete_btn.setObjectName("deleteBtn")
        self.delete_btn.clicked.connect(self.delete_face)
        delete_layout.addWidget(self.delete_btn)
        layout.addLayout(delete_layout)
        
        # Status
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet("color: #888; padding: 5px;")
        layout.addWidget(self.status_label)
        
        self.setLayout(layout)
        self.update_face_list()
    
    def update_face_list(self):
        """Cập nhật danh sách khuôn mặt"""
        self.face_list.clear()
        self.face_register.load_encodings()
        unique_names = list(set(self.face_register.known_names))
        for name in sorted(unique_names):
            self.face_list.addItem(name)
    
    def start_registration(self):
        """Bắt đầu đăng ký - Đóng dialog và mở camera"""
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Warning", "Please enter a name!")
            return
        
        if name in self.face_register.known_names:
            QMessageBox.warning(self, "Warning", f"'{name}' already registered!")
            return
        
        # Kiểm tra đã đủ 2 người chưa (fix cứng)
        parent = self.parent()
        if hasattr(parent, 'user_mapping') and parent.user_mapping.is_full():
            QMessageBox.warning(
                self, "Warning", 
                "Đã đủ 2 người! Hệ thống chỉ hỗ trợ 2 người.\nVui lòng xóa người cũ trước khi đăng ký mới."
            )
            return
        
        # Lưu tên để dùng sau
        self.registration_name = name
        
        # Đóng dialog và gửi signal để main window xử lý
        self.registration_started.emit(name)
        self.hide()  # Ẩn dialog, không đóng hoàn toàn
    
    def delete_face(self):
        """Xóa khuôn mặt đã chọn"""
        current_item = self.face_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Warning", "Please select a face to delete!")
            return
        
        name = current_item.text()
        reply = QMessageBox.question(
            self, "Confirm", 
            f"Delete '{name}'? This cannot be undone!",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # Delete from database
            self.face_register.load_encodings()
            indices_to_remove = [i for i, n in enumerate(self.face_register.known_names) if n == name]
            
            for idx in reversed(indices_to_remove):
                del self.face_register.known_encodings[idx]
                del self.face_register.known_names[idx]
            
            self.face_register.save_encodings()
            
            # Delete folder
            face_dir = os.path.join(self.face_register.faces_dir, name)
            if os.path.exists(face_dir):
                shutil.rmtree(face_dir)
            
            # Xóa mapping
            parent = self.parent()
            if hasattr(parent, 'user_mapping'):
                parent.user_mapping.delete_person(name)
            
            self.update_face_list()
            # Reload recognizer in parent
            if hasattr(parent, 'face_recognizer'):
                parent.face_recognizer = FaceRecognizer()
            
            QMessageBox.information(self, "Success", f"Deleted '{name}' successfully!")
            self.status_label.setText(f"Deleted '{name}'")
            self.status_label.setStyleSheet("color: #00ff00; padding: 5px;")


class FaceRecognitionApp(QMainWindow):
    """Ứng dụng nhận diện khuôn mặt - Professional UI"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Face Recognition System")
        self.setGeometry(100, 100, 1200, 850)
        
        # Khởi tạo modules
        self.camera_manager = CameraManager()
        self.face_register = FaceRegister()
        self.face_recognizer = FaceRecognizer()
        self.user_mapping = UserMapping()  # Map tên → user01/user02
        
        # Firebase controller (optional)
        self.firebase_controller = None
        if FIREBASE_AVAILABLE:
            try:
                self.firebase_controller = FirebaseController()
                if self.firebase_controller.initialized:
                    print("[OK] Firebase connected - Smart home features enabled!")
                else:
                    print("[WARN] Firebase not initialized - Smart home features disabled")
            except Exception as e:
                print(f"[WARN] Firebase error: {e} - Smart home features disabled")
        
        # Recognition state machine
        self.recognition_state = "IDLE"  # IDLE, SHOWING
        self.cooldown_start_time = 0
        self.cooldown_duration = 3.0  # 3 giây
        
        # Current detection
        self.current_detected_name = None
        self.current_detected_user_id = None
        self.current_face_image = None
        
        # Check-in/out tracking
        self.user_status = {}  # {user_id: True=checkedin, False=checkedout}
        self.active_user_on_firebase = None  # User đang active trên Firebase
        
        # FPS tracking
        self.fps_counter = 0
        self.fps_time = time.time()
        self.current_fps = 0
        
        # Timer
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        
        # DateTime timer
        self.datetime_timer = QTimer()
        self.datetime_timer.timeout.connect(self.update_datetime)
        self.datetime_timer.start(1000)  # Update mỗi giây
        
        # Quản lý đăng ký
        self.is_registering = False
        self.registration_thread = None
        self.cancel_flag = {'cancelled': False}
        self.management_dialog = None
        
        # Setup UI
        self.setup_ui()
        
        # AUTO-START CAMERA
        QTimer.singleShot(500, self.auto_start)
    
    def setup_ui(self):
        """Thiết lập giao diện chuyên nghiệp"""
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout()
        main_widget.setLayout(main_layout)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)
        
        # === HEADER ===
        header_layout = QHBoxLayout()
        
        # Title
        title = QLabel("🏠 Smart Home - Face Recognition")
        title.setFont(QFont("Segoe UI", 26, QFont.Bold))
        title.setStyleSheet("""
            QLabel {
                color: #00d4ff;
                padding: 12px 0px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00d4ff, stop:1 #00ff88);
                -webkit-background-clip: text;
                background-clip: text;
            }
        """)
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # DateTime Label (góc trên phải)
        self.datetime_label = QLabel()
        self.datetime_label.setFont(QFont("Segoe UI", 13, QFont.Bold))
        self.datetime_label.setStyleSheet("""
            QLabel {
                color: #ffffff;
                background-color: rgba(0, 212, 255, 0.15);
                padding: 12px 20px;
                border-radius: 12px;
                border: 2px solid rgba(0, 212, 255, 0.4);
            }
        """)
        self.update_datetime()  # Cập nhật ngay lần đầu
        header_layout.addWidget(self.datetime_label)
        
        header_layout.addSpacing(15)
        
        # FPS Label
        self.fps_label = QLabel("FPS: --")
        self.fps_label.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.fps_label.setStyleSheet("""
            QLabel {
                color: #00ff88;
                background-color: rgba(0, 255, 136, 0.1);
                padding: 10px 18px;
                border-radius: 10px;
                border: 2px solid rgba(0, 255, 136, 0.3);
            }
        """)
        header_layout.addWidget(self.fps_label)
        
        header_layout.addSpacing(15)
        
        # Change Camera button
        self.change_camera_btn = QPushButton("📷 Đổi Camera")
        self.change_camera_btn.setFont(QFont("Segoe UI", 11, QFont.Bold))
        self.change_camera_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #00aaff, stop:1 #0088cc);
                color: white;
                padding: 10px 20px;
                border-radius: 10px;
                border: 2px solid #0099dd;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #00bbff, stop:1 #0099dd);
                border: 2px solid #00aaff;
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #0088cc, stop:1 #0077bb);
            }
        """)
        self.change_camera_btn.clicked.connect(self.change_camera)
        header_layout.addWidget(self.change_camera_btn)
        
        header_layout.addSpacing(10)
        
        # Management button
        self.manage_btn = QPushButton("Management")
        self.manage_btn.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.manage_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #0066cc, stop:1 #004499);
                color: white;
                padding: 12px 24px;
                border-radius: 10px;
                border: 2px solid #0055aa;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #0077dd, stop:1 #0055bb);
                border: 2px solid #0066cc;
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #004499, stop:1 #003388);
            }
        """)
        self.manage_btn.clicked.connect(self.open_management)
        header_layout.addWidget(self.manage_btn)
        
        # Cancel registration button (hidden initially)
        self.cancel_reg_btn = QPushButton("Cancel Registration")
        self.cancel_reg_btn.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.cancel_reg_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #cc0000, stop:1 #990000);
                color: white;
                padding: 12px 24px;
                border-radius: 10px;
                border: 2px solid #aa0000;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #dd1111, stop:1 #bb0000);
                border: 2px solid #cc0000;
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #990000, stop:1 #880000);
            }
        """)
        self.cancel_reg_btn.clicked.connect(self.cancel_registration)
        self.cancel_reg_btn.hide()
        header_layout.addWidget(self.cancel_reg_btn)
        
        main_layout.addLayout(header_layout)
        
        # === CAMERA + INFO LAYOUT ===
        camera_info_layout = QHBoxLayout()
        camera_info_layout.setSpacing(20)
        
        # Camera preview
        self.video_label = QLabel()
        self.video_label.setFixedSize(900, 680)
        self.video_label.setStyleSheet("""
            QLabel {
                background-color: #0a0a0a;
                border: 3px solid rgba(0, 212, 255, 0.5);
                border-radius: 15px;
            }
        """)
        self.video_label.setAlignment(Qt.AlignCenter)
        self.video_label.setText("Initializing Camera...")
        camera_info_layout.addWidget(self.video_label)
        
        # Right side - Info panel
        info_panel = QVBoxLayout()
        info_panel.setSpacing(20)
        
        # Face preview
        self.face_preview_label = QLabel()
        self.face_preview_label.setFixedSize(300, 300)
        self.face_preview_label.setStyleSheet("""
            QLabel {
                background-color: #1a1a1a;
                border: 3px solid rgba(0, 255, 136, 0.4);
                border-radius: 15px;
            }
        """)
        self.face_preview_label.setAlignment(Qt.AlignCenter)
        self.face_preview_label.setText("No Face")
        info_panel.addWidget(self.face_preview_label)
        
        # Name label
        self.name_label = QLabel("Waiting...")
        self.name_label.setAlignment(Qt.AlignCenter)
        self.name_label.setFont(QFont("Segoe UI", 22, QFont.Bold))
        self.name_label.setStyleSheet("""
            QLabel {
                color: #888;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #1a1a1a, stop:1 #2a2a2a);
                padding: 20px;
                border-radius: 12px;
                border: 2px solid rgba(255, 255, 255, 0.1);
            }
        """)
        self.name_label.setWordWrap(True)
        info_panel.addWidget(self.name_label)
        
        # Check-in/out status
        self.checkinout_label = QLabel("Chưa có ai")
        self.checkinout_label.setAlignment(Qt.AlignCenter)
        self.checkinout_label.setFont(QFont("Segoe UI", 16, QFont.Bold))
        self.checkinout_label.setStyleSheet("""
            QLabel {
                color: #888;
                background-color: rgba(255, 255, 255, 0.05);
                padding: 18px;
                border-radius: 12px;
                border: 2px solid rgba(255, 255, 255, 0.1);
            }
        """)
        self.checkinout_label.setWordWrap(True)
        info_panel.addWidget(self.checkinout_label)
        
        info_panel.addStretch()
        
        camera_info_layout.addLayout(info_panel)
        main_layout.addLayout(camera_info_layout)
        
        
        # Status label
        self.status_label = QLabel("System Ready")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setFont(QFont("Segoe UI", 13, QFont.Bold))
        self.status_label.setStyleSheet("""
            QLabel {
                color: #00ff88;
                background-color: rgba(0, 255, 136, 0.1);
                padding: 10px;
                border-radius: 8px;
                border: 1px solid rgba(0, 255, 136, 0.3);
            }
        """)
        main_layout.addWidget(self.status_label)
    
    def update_datetime(self):
        """Cập nhật ngày giờ hiện tại"""
        now = datetime.now()
        date_str = now.strftime("%d/%m/%Y")
        time_str = now.strftime("%H:%M:%S")
        day_str = now.strftime("%A")
        
        # Chuyển tên ngày sang tiếng Việt
        day_map = {
            "Monday": "Thứ Hai",
            "Tuesday": "Thứ Ba",
            "Wednesday": "Thứ Tư",
            "Thursday": "Thứ Năm",
            "Friday": "Thứ Sáu",
            "Saturday": "Thứ Bảy",
            "Sunday": "Chủ Nhật"
        }
        day_vn = day_map.get(day_str, day_str)
        
        self.datetime_label.setText(f"{day_vn}\n{date_str}\n{time_str}")
    
    def open_management(self):
        """Mở dialog quản lý"""
        dialog = PasswordDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            password = dialog.get_password()
            if password == "admin":
                self.management_dialog = ManagementDialog(self.face_register, self)
                # Kết nối signals
                self.management_dialog.registration_started.connect(self.start_registration_from_dialog)
                self.management_dialog.exec_()
            else:
                QMessageBox.warning(self, "Access Denied", "Incorrect password!")
    
    def start_registration_from_dialog(self, name):
        """Bắt đầu đăng ký từ dialog (đã đóng dialog)"""
        self.is_registering = True
        self.cancel_flag = {'cancelled': False}
        self.registration_name = name  # Lưu tên để dùng khi hoàn thành
        
        # Hiển thị nút Cancel
        self.cancel_reg_btn.show()
        self.manage_btn.setEnabled(False)
        
        # Hiển thị thông báo trên camera
        self.name_label.setText(f"Registering: {name}\nRotate your head slowly...")
        self.name_label.setStyleSheet("""
            QLabel {
                color: #ff9900;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3a2a1a, stop:1 #4a3a2a);
                padding: 20px;
                border-radius: 10px;
                border: 2px solid #ff9900;
                font-size: 28px;
                font-weight: bold;
            }
        """)
        self.status_label.setText(f"Registering: {name}...")
        self.status_label.setStyleSheet("color: #ff9900; padding: 5px;")
        
        # Start registration thread
        self.registration_thread = FaceRegistrationThread(
            self.face_register, name, self.camera_manager, self.cancel_flag
        )
        self.registration_thread.progress_update.connect(self.on_registration_progress)
        self.registration_thread.finished.connect(self.on_registration_finished)
        self.registration_thread.start()
    
    def cancel_registration(self):
        """Hủy đăng ký"""
        self.cancel_flag['cancelled'] = True
        self.cancel_reg_btn.setEnabled(False)
        self.status_label.setText("⏳ Cancelling...")
        self.status_label.setStyleSheet("color: #ff9900; padding: 5px;")
    
    def on_registration_progress(self, current, total, frame, location, message):
        """Cập nhật tiến trình đăng ký"""
        if frame is not None:
            # Vẽ box nếu có
            if location is not None:
                x, y, w, h = location
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            
            # Hiển thị message
            if message:
                cv2.putText(frame, message, (20, 40), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Progress
            progress_text = f"{current}/{total} frames"
            cv2.putText(frame, progress_text, (20, 80), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            # Hiển thị
            height, width, channel = frame.shape
            bytes_per_line = 3 * width
            q_image = QImage(frame.data, width, height, bytes_per_line, QImage.Format_RGB888).rgbSwapped()
            pixmap = QPixmap.fromImage(q_image)
            scaled_pixmap = pixmap.scaled(
                self.video_label.width(), 
                self.video_label.height(), 
                Qt.KeepAspectRatio, 
                Qt.SmoothTransformation
            )
            self.video_label.setPixmap(scaled_pixmap)
        
        # Update name label
        progress_pct = int((current / total) * 100) if total > 0 else 0
        self.name_label.setText(f"Training... {progress_pct}% ({current}/{total})")
    
    def on_registration_finished(self, success, message):
        """Hoàn thành đăng ký"""
        self.is_registering = False
        
        # Ẩn nút Cancel
        self.cancel_reg_btn.hide()
        self.manage_btn.setEnabled(True)
        
        if success:
            # Tự động map tên → user01/user02
            if hasattr(self, 'registration_name') and self.registration_name:
                user_id = self.user_mapping.register_person(self.registration_name)
                if user_id:
                    QMessageBox.information(
                        self, "Success", 
                        f"{message}\n\nĐã map '{self.registration_name}' → {user_id}"
                    )
                else:
                    QMessageBox.warning(
                        self, "Warning", 
                        f"{message}\n\nNhưng không thể map (đã đủ 2 người)"
                    )
            else:
                QMessageBox.information(self, "Success", message)
            
            self.status_label.setText("✅ Registration complete!")
            self.status_label.setStyleSheet("color: #00ff00; padding: 5px;")
            
            # Reload recognizer
            self.face_recognizer = FaceRecognizer()
            
            # Reset name label
            self.name_label.setText("Waiting for faces...")
            self.name_label.setStyleSheet("""
                QLabel {
                    color: #888;
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #1a1a1a, stop:1 #2a2a2a);
                    padding: 20px;
                    border-radius: 12px;
                    border: 2px solid rgba(255, 255, 255, 0.1);
                }
            """)
            
            # Mở lại dialog quản lý
            if self.management_dialog:
                self.management_dialog.update_face_list()
                self.management_dialog.name_input.clear()
                self.management_dialog.show()
        else:
            if "cancelled" not in message.lower():
                QMessageBox.warning(self, "Failed", message)
            self.status_label.setText("❌ Registration cancelled" if "cancelled" in message.lower() else "❌ Registration failed")
            self.status_label.setStyleSheet("color: #ff0000; padding: 5px;")
            
            # Reset name label
            self.name_label.setText("Waiting for faces...")
            self.name_label.setStyleSheet("""
                QLabel {
                    color: #888;
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #1a1a1a, stop:1 #2a2a2a);
                    padding: 20px;
                    border-radius: 12px;
                    border: 2px solid rgba(255, 255, 255, 0.1);
                }
            """)
            
            # Mở lại dialog quản lý
            if self.management_dialog:
                self.management_dialog.show()
    
    def change_camera(self):
        """Đổi camera"""
        # Đóng camera hiện tại
        if self.timer.isActive():
            self.timer.stop()
        self.camera_manager.release()
        
        # Hiển thị dialog chọn camera
        dialog = CameraSelectionDialog(self.camera_manager, self)
        if dialog.exec_() == QDialog.Accepted:
            camera_id = dialog.get_selected_camera()
            if camera_id is not None and camera_id >= 0:
                self.open_camera_with_id(camera_id)
            else:
                QMessageBox.warning(self, "Lỗi", "Không thể chọn camera này!")
        else:
            # Nếu hủy, mở lại camera cũ
            if self.camera_manager.available_cameras:
                self.open_camera_with_id(self.camera_manager.camera_index)
    
    def open_camera_with_id(self, camera_id):
        """Mở camera với ID cụ thể"""
        camera_opened = self.camera_manager.open_camera(camera_id)
        
        if camera_opened:
            self.timer.start(16)  # 60 FPS
            self.status_label.setText(f"✅ Camera {camera_id} đang chạy - Recognition ON")
            self.status_label.setStyleSheet("""
                QLabel {
                    color: #00ff88;
                    background-color: rgba(0, 255, 136, 0.1);
                    padding: 10px;
                    border-radius: 8px;
                    border: 1px solid rgba(0, 255, 136, 0.3);
                }
            """)
        else:
            self.status_label.setText(f"❌ Không thể mở Camera {camera_id}")
            self.status_label.setStyleSheet("""
                QLabel {
                    color: #ff0000;
                    background-color: rgba(255, 0, 0, 0.1);
                    padding: 10px;
                    border-radius: 8px;
                    border: 1px solid rgba(255, 0, 0, 0.3);
                }
            """)
            QMessageBox.warning(
                self, "Lỗi Camera", 
                f"Không thể mở Camera {camera_id}!\n\n"
                "Kiểm tra:\n"
                "- Camera đã được kết nối chưa?\n"
                "- Camera đang được ứng dụng khác sử dụng?\n"
                "- Thử chọn camera khác"
            )
    
    def auto_start(self):
        """Tự động khởi động camera - Hiển thị dialog chọn camera"""
        # Tìm tất cả camera
        self.camera_manager.detect_available_cameras(max_cameras=10)
        
        # Hiển thị dialog chọn camera
        dialog = CameraSelectionDialog(self.camera_manager, self)
        if dialog.exec_() == QDialog.Accepted:
            camera_id = dialog.get_selected_camera()
            if camera_id is not None and camera_id >= 0:
                self.open_camera_with_id(camera_id)
            else:
                # Fallback: thử camera đầu tiên
                if self.camera_manager.available_cameras:
                    self.open_camera_with_id(self.camera_manager.available_cameras[0])
                else:
                    self.open_camera_with_id(0)
        else:
            # Nếu hủy, thử camera đầu tiên
            if self.camera_manager.available_cameras:
                self.open_camera_with_id(self.camera_manager.available_cameras[0])
            else:
                self.open_camera_with_id(0)
    
    def update_frame(self):
        """Cập nhật frame - State machine cho recognition"""
        ret, frame = self.camera_manager.read_frame()
        if not ret or frame is None:
            self.video_label.setText("Camera Error")
            return
        
        # Validate frame format
        if frame.size == 0 or len(frame.shape) < 2:
            return
        
        # Ensure frame is valid numpy array
        try:
            if not isinstance(frame, np.ndarray):
                return
            if frame.dtype != np.uint8:
                frame = frame.astype(np.uint8)
        except Exception as e:
            print(f"[ERROR] Frame validation failed: {e}")
            return
        
        # Calculate FPS
        self.fps_counter += 1
        current_time = time.time()
        if current_time - self.fps_time >= 1.0:
            self.current_fps = self.fps_counter
            self.fps_label.setText(f"FPS: {self.current_fps}")
            self.fps_counter = 0
            self.fps_time = current_time
        
        # Nếu đang đăng ký, chỉ hiển thị frame
        if self.is_registering:
            height, width, channel = frame.shape
            bytes_per_line = 3 * width
            q_image = QImage(frame.data, width, height, bytes_per_line, QImage.Format_RGB888).rgbSwapped()
            pixmap = QPixmap.fromImage(q_image)
            scaled = pixmap.scaled(self.video_label.width(), self.video_label.height(), 
                                  Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.video_label.setPixmap(scaled)
            return
        
        # STATE MACHINE
        if self.recognition_state == "IDLE":
            # Đang nhận diện
            try:
                display_frame, face_info_list = self.face_recognizer.process_frame(frame.copy())
            except Exception as e:
                print(f"[ERROR] Face recognition failed: {e}")
                # Fallback: just display the frame without recognition
                display_frame = frame.copy()
                face_info_list = []
            
            if len(face_info_list) > 0:
                face_info = face_info_list[0]
                detected_name = face_info.get("name", "Unknown")
                
                if detected_name != "Unknown":
                    # Nhận diện được → Xử lý
                    self.current_detected_name = detected_name
                    user_id = self.user_mapping.get_user_id(detected_name)
                    self.current_detected_user_id = user_id
                    
                    # Cắt ảnh khuôn mặt
                    # face_info["location"] format: (x, y, w, h) - ĐÃ ĐƯỢC SCALE x5
                    if "location" in face_info:
                        x, y, w, h = face_info["location"]
                        
                        # Padding
                        padding = 60
                        h_frame, w_frame = frame.shape[:2]
                        y1 = max(0, y - padding)
                        y2 = min(h_frame, y + h + padding)
                        x1 = max(0, x - padding)
                        x2 = min(w_frame, x + w + padding)
                        
                        # Cắt từ frame GỐC
                        face_crop = frame[y1:y2, x1:x2].copy()
                        
                        print(f"[DEBUG] location: x={x} y={y} w={w} h={h}")
                        print(f"[DEBUG] crop: y1={y1} y2={y2} x1={x1} x2={x2}")
                        print(f"[DEBUG] face_crop.shape: {face_crop.shape if face_crop.size > 0 else 'empty'}")
                        
                        if face_crop.size > 0 and face_crop.shape[0] > 10 and face_crop.shape[1] > 10:
                            # Convert BGR to RGB
                            face_crop_rgb = cv2.cvtColor(face_crop, cv2.COLOR_BGR2RGB)
                            
                            h_crop, w_crop, ch = face_crop_rgb.shape
                            bytes_per_line = ch * w_crop
                            q_img = QImage(face_crop_rgb.data, w_crop, h_crop, bytes_per_line, 
                                          QImage.Format_RGB888)
                            
                            if not q_img.isNull():
                                pixmap = QPixmap.fromImage(q_img)
                                scaled = pixmap.scaled(280, 280, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                                self.face_preview_label.setPixmap(scaled)
                                self.face_preview_label.setStyleSheet("""
                                    QLabel {
                                        background-color: #1a1a1a;
                                        border: 3px solid rgba(0, 255, 136, 0.6);
                                        border-radius: 15px;
                                    }
                                """)
                                print(f"[SUCCESS] Preview updated! Size: {w_crop}x{h_crop}")
                            else:
                                print("[ERROR] QImage is NULL!")
                        else:
                            print(f"[ERROR] Face crop invalid")
                    
                    # Hiển thị tên
                    self.name_label.setText(detected_name)
                    self.name_label.setStyleSheet("""
                        QLabel {
                            color: #00ff88;
                            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #1a3a2a, stop:1 #2a4a3a);
                            padding: 20px;
                            border-radius: 12px;
                            border: 3px solid #00ff88;
                        }
                    """)
                    
                    # LOGIC: Toggle check-in/out, nhưng ĐỔI Firebase ngay
                    if user_id:
                        is_checked_in = self.user_status.get(user_id, False)
                        
                        if not is_checked_in:
                            # CHECK-IN
                            self.user_status[user_id] = True
                            
                            if self.firebase_controller and self.firebase_controller.initialized:
                                self.firebase_controller.log_check_in(user_id, detected_name)
                                # ĐỔI Firebase sang user này (để ESP32 bật đèn tương ứng)
                                self.firebase_controller.set_active_user(user_id)
                                self.active_user_on_firebase = user_id
                            
                            self.checkinout_label.setText(f"✅ CHECK-IN: {detected_name}")
                            self.checkinout_label.setStyleSheet("""
                                QLabel {
                                    color: white;
                                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                        stop:0 #2d7a2d, stop:1 #3d8a3d);
                                    padding: 18px;
                                    border-radius: 12px;
                                    border: 3px solid #00ff88;
                                }
                            """)
                        else:
                            # CHECK-OUT (User này xuất hiện lần 2)
                            self.user_status[user_id] = False
                            
                            if self.firebase_controller and self.firebase_controller.initialized:
                                self.firebase_controller.log_check_out(user_id, detected_name)
                                # Nếu user này đang active trên Firebase → XÓA
                                if self.active_user_on_firebase == user_id:
                                    self.firebase_controller.set_active_user(None)
                                    self.active_user_on_firebase = None
                            
                            self.checkinout_label.setText(f"❌ CHECK-OUT: {detected_name}")
                            self.checkinout_label.setStyleSheet("""
                                QLabel {
                                    color: white;
                                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                        stop:0 #7a2d2d, stop:1 #8a3d3d);
                                    padding: 18px;
                                    border-radius: 12px;
                                    border: 3px solid #ff6666;
                                }
                            """)
                    
                    # Chuyển sang SHOWING
                    self.recognition_state = "SHOWING"
                    self.cooldown_start_time = current_time
            
            # Hiển thị camera frame
            height, width, channel = display_frame.shape
            bytes_per_line = 3 * width
            q_image = QImage(display_frame.data, width, height, bytes_per_line, 
                           QImage.Format_RGB888).rgbSwapped()
            pixmap = QPixmap.fromImage(q_image)
            scaled = pixmap.scaled(self.video_label.width(), self.video_label.height(), 
                                 Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.video_label.setPixmap(scaled)
        
        elif self.recognition_state == "SHOWING":
            # Đang hiển thị kết quả, không nhận diện
            # Chỉ hiển thị camera frame bình thường
            height, width, channel = frame.shape
            bytes_per_line = 3 * width
            q_image = QImage(frame.data, width, height, bytes_per_line, 
                           QImage.Format_RGB888).rgbSwapped()
            pixmap = QPixmap.fromImage(q_image)
            scaled = pixmap.scaled(self.video_label.width(), self.video_label.height(), 
                                 Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.video_label.setPixmap(scaled)
            
            # Sau 3s → Xóa và chuyển về IDLE
            if current_time - self.cooldown_start_time >= self.cooldown_duration:
                # Xóa ảnh preview
                self.face_preview_label.clear()
                self.face_preview_label.setText("No Face")
                self.face_preview_label.setStyleSheet("""
                    QLabel {
                        background-color: #1a1a1a;
                        border: 3px solid rgba(255, 255, 255, 0.1);
                        border-radius: 15px;
                        color: #888;
                    }
                """)
                
                # Xóa tên
                self.name_label.setText("Waiting...")
                self.name_label.setStyleSheet("""
                    QLabel {
                        color: #888;
                        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                            stop:0 #1a1a1a, stop:1 #2a2a2a);
                        padding: 20px;
                        border-radius: 12px;
                        border: 2px solid rgba(255, 255, 255, 0.1);
                    }
                """)
                
                # Xóa check-in/out label
                self.checkinout_label.setText("---")
                self.checkinout_label.setStyleSheet("""
                    QLabel {
                        color: #888;
                        background-color: rgba(255, 255, 255, 0.05);
                        padding: 18px;
                        border-radius: 12px;
                        border: 2px solid rgba(255, 255, 255, 0.1);
                    }
                """)
                
                # Reset
                self.current_detected_name = None
                self.current_detected_user_id = None
                self.current_face_image = None
                
                # KHÔNG XÓA Firebase (giữ nguyên user đang active)
                # Chỉ xóa khi check-out
                
                # Chuyển về IDLE
                self.recognition_state = "IDLE"
    
    def closeEvent(self, event):
        """Đóng ứng dụng"""
        self.timer.stop()
        self.camera_manager.release()
        event.accept()


def main():
    app = QApplication(sys.argv)
    
    # Professional dark theme
    app.setStyle("Fusion")
    app.setStyleSheet("""
        QMainWindow {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #0f0f0f, stop:1 #1a1a1a);
        }
        QWidget {
            background-color: transparent;
            color: white;
        }
    """)
    
    window = FaceRecognitionApp()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
