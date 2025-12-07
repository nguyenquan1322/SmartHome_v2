"""
HỆ THỐNG NHẬN DIỆN KHUÔN MẶT - SIMPLE VERSION
- Camera tự động mở
- Tự động nhận diện (face_recognition + OpenCV)
- UI đơn giản
- Quản lý khuôn mặt (password: admin)
"""

import sys
import cv2
import time
import os
import shutil
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QMessageBox, QDialog, QListWidget,
    QListWidgetItem, QDialogButtonBox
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
        
        self.register_btn = QPushButton("📝 Register")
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
        self.delete_btn = QPushButton("🗑️ Delete Selected")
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
        
        # Track last detected user_id (tránh spam Firebase)
        self.last_detected_user_id = None
        self.last_detection_time = 0
        
        # Timer
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        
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
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)
        
        # === HEADER ===
        header_layout = QHBoxLayout()
        title = QLabel("Face Recognition System")
        title.setFont(QFont("Arial", 20, QFont.Bold))
        title.setStyleSheet("color: #00ff00; padding: 10px;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Management button
        self.manage_btn = QPushButton("⚙️ Management")
        self.manage_btn.setFont(QFont("Arial", 12, QFont.Bold))
        self.manage_btn.setStyleSheet("""
            QPushButton {
                background-color: #0066cc;
                color: white;
                padding: 10px 20px;
                border-radius: 5px;
                border: none;
            }
            QPushButton:hover {
                background-color: #0052a3;
            }
        """)
        self.manage_btn.clicked.connect(self.open_management)
        header_layout.addWidget(self.manage_btn)
        
        # Cancel registration button (hidden initially)
        self.cancel_reg_btn = QPushButton("❌ Cancel Registration")
        self.cancel_reg_btn.setFont(QFont("Arial", 12, QFont.Bold))
        self.cancel_reg_btn.setStyleSheet("""
            QPushButton {
                background-color: #cc0000;
                color: white;
                padding: 10px 20px;
                border-radius: 5px;
                border: none;
            }
            QPushButton:hover {
                background-color: #a30000;
            }
        """)
        self.cancel_reg_btn.clicked.connect(self.cancel_registration)
        self.cancel_reg_btn.hide()
        header_layout.addWidget(self.cancel_reg_btn)
        
        main_layout.addLayout(header_layout)
        
        # === CAMERA PREVIEW (DÀI HƠN) ===
        self.video_label = QLabel()
        self.video_label.setFixedSize(1150, 600)  # Dài hơn
        self.video_label.setStyleSheet("""
            QLabel {
                background-color: #0a0a0a;
                border: 3px solid #333;
                border-radius: 10px;
            }
        """)
        self.video_label.setAlignment(Qt.AlignCenter)
        self.video_label.setText("🎥 Initializing Camera...")
        main_layout.addWidget(self.video_label, alignment=Qt.AlignCenter)
        
        # === TÊN (PHÍA DƯỚI) ===
        # Tên người nhận diện
        self.name_label = QLabel("Waiting for faces...")
        self.name_label.setAlignment(Qt.AlignCenter)
        self.name_label.setFont(QFont("Arial", 28, QFont.Bold))
        self.name_label.setStyleSheet("""
            QLabel {
                color: #888;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #1a1a1a, stop:1 #2a2a2a);
                padding: 20px;
                border-radius: 10px;
                border: 2px solid #333;
            }
        """)
        main_layout.addWidget(self.name_label)
        
        # Status label
        self.status_label = QLabel("System Ready")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setFont(QFont("Arial", 11))
        self.status_label.setStyleSheet("color: #888; padding: 5px;")
        main_layout.addWidget(self.status_label)
    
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
        self.status_label.setText(f"📝 Registering: {name}...")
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
                    border-radius: 10px;
                    border: 2px solid #333;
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
                    border-radius: 10px;
                    border: 2px solid #333;
                }
            """)
            
            # Mở lại dialog quản lý
            if self.management_dialog:
                self.management_dialog.show()
    
    def auto_start(self):
        """Tự động khởi động camera"""
        self.camera_manager.detect_available_cameras()
        
        camera_opened = False
        if self.camera_manager.available_cameras:
            camera_id = self.camera_manager.available_cameras[0]
            camera_opened = self.camera_manager.open_camera(camera_id)
        else:
            camera_opened = self.camera_manager.open_camera(0)
        
        if camera_opened:
            self.timer.start(33)  # 33ms = 30 FPS (MƯỢT)
            self.status_label.setText("✅ Camera running - Auto recognition ON")
            self.status_label.setStyleSheet("color: #00ff00; padding: 5px;")
        else:
            self.status_label.setText("❌ Failed to open camera")
            self.status_label.setStyleSheet("color: #ff0000; padding: 5px;")
    
    def update_frame(self):
        """Cập nhật frame - Tự động nhận diện (Simple version)"""
        ret, frame = self.camera_manager.read_frame()
        if not ret or frame is None:
            self.video_label.setText("❌ Camera Error")
            return
        
        # Nếu đang đăng ký, chỉ hiển thị frame
        if self.is_registering:
            return
        
        # TỰ ĐỘNG NHẬN DIỆN (Simple version - đã có draw)
        display_frame, face_info_list = self.face_recognizer.process_frame(frame.copy())
        
        # Lấy danh sách tên được nhận diện
        detected_names = []
        has_unknown = False
        
        for face_info in face_info_list:
            name = face_info.get("name", "Unknown")
            if name == "Unknown":
                has_unknown = True
            elif name not in detected_names:
                detected_names.append(name)
        
        # FIREBASE: Map tên → user01/user02 → gửi active_user
        if self.firebase_controller and self.firebase_controller.initialized:
            current_time = time.time()
            
            # Nếu có người được nhận diện
            if len(detected_names) > 0:
                person_name = detected_names[0]
                
                # Map tên → user_id (user01 hoặc user02)
                user_id = self.user_mapping.get_user_id(person_name)
                
                if user_id:
                    # Chỉ gửi khi user_id mới hoặc sau 5 giây
                    if (user_id != self.last_detected_user_id or 
                        current_time - self.last_detection_time > 5):
                        self.firebase_controller.set_active_user(user_id)
                        self.last_detected_user_id = user_id
                        self.last_detection_time = current_time
                else:
                    # Người này chưa được map
                    if self.last_detected_user_id is not None:
                        if current_time - self.last_detection_time > 3:
                            self.firebase_controller.set_active_user(None)
                            self.last_detected_user_id = None
                            self.last_detection_time = 0
            
            # Nếu không có ai
            elif self.last_detected_user_id is not None:
                if current_time - self.last_detection_time > 3:
                    self.firebase_controller.set_active_user(None)
                    self.last_detected_user_id = None
                    self.last_detection_time = 0
        
        # Hiển thị tên trên label
        if len(detected_names) > 0:
            names_text = ", ".join(detected_names)
            self.name_label.setText(f"👤 {names_text}")
            self.name_label.setStyleSheet("""
                QLabel {
                    color: #00ff00;
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #1a3a1a, stop:1 #2a4a2a);
                    padding: 20px;
                    border-radius: 10px;
                    border: 2px solid #00ff00;
                }
            """)
        elif has_unknown:
            self.name_label.setText("⚠️ Unknown")
            self.name_label.setStyleSheet("""
                QLabel {
                    color: #ff9900;
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #3a2a1a, stop:1 #4a3a2a);
                    padding: 20px;
                    border-radius: 10px;
                    border: 2px solid #ff9900;
                }
            """)
        else:
            self.name_label.setText("Waiting for faces...")
            self.name_label.setStyleSheet("""
                QLabel {
                    color: #888;
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #1a1a1a, stop:1 #2a2a2a);
                    padding: 20px;
                    border-radius: 10px;
                    border: 2px solid #333;
                }
            """)
        
        # Hiển thị frame (đã có vẽ sẵn từ process_frame)
        height, width, channel = display_frame.shape
        bytes_per_line = 3 * width
        q_image = QImage(display_frame.data, width, height, bytes_per_line, QImage.Format_RGB888).rgbSwapped()
        pixmap = QPixmap.fromImage(q_image)
        
        scaled_pixmap = pixmap.scaled(
            self.video_label.width(), 
            self.video_label.height(), 
            Qt.KeepAspectRatio, 
            Qt.SmoothTransformation
        )
        self.video_label.setPixmap(scaled_pixmap)
    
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
            background-color: #1a1a1a;
        }
        QWidget {
            background-color: #1a1a1a;
            color: white;
        }
    """)
    
    window = FaceRecognitionApp()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
